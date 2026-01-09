"""
Documents Router
Handles document library management with GraphRAG integration
"""
import logging
from fastapi import APIRouter, Depends, Query, HTTPException, status, UploadFile, File, BackgroundTasks
from fastapi.responses import StreamingResponse
from typing import List, Optional
from sqlalchemy.orm import Session

from app.schemas.documents.document import (
    DocumentLibraryCreate,
    DocumentLibraryUpdate,
    DocumentLibraryResponse,
    DocumentLibraryWithFiles,
    DocumentFileResponse,
    DocumentLibraryStats,
    DocumentQueryRequest,
    DocumentQueryResponse,
)
from app.services.documents.reference_dataset_service import DocumentLibraryService
from app.services.documents.reference_file_service import DocumentFileService
from app.dependencies import TeacherUser, DBSession

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/documents", tags=["Documents"])


# ==================== Dependency Helpers ====================

def get_library_service(db: Session = Depends()) -> DocumentLibraryService:
    from app.database import get_db
    return DocumentLibraryService(next(get_db()))


def get_file_service(db: Session = Depends()) -> DocumentFileService:
    from app.database import get_db
    return DocumentFileService(next(get_db()))


# ==================== Library Endpoints ====================

@router.post("/libraries", response_model=DocumentLibraryResponse, status_code=status.HTTP_201_CREATED)
async def create_library(
    request: DocumentLibraryCreate,
    db: DBSession,
    current_user: TeacherUser
):
    """Tạo bộ tài liệu tham khảo mới"""
    library_service = DocumentLibraryService(db)

    data = request.model_dump()
    data["teacher_id"] = current_user.id
    data["usersid"] = current_user.id

    library = library_service.create(data)
    db.commit()
    db.refresh(library)

    return library


@router.get("/libraries", response_model=List[DocumentLibraryResponse])
async def list_libraries(
    db: DBSession,
    current_user: TeacherUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100)
):
    """Danh sách bộ tài liệu của giáo viên"""
    library_service = DocumentLibraryService(db)
    return library_service.get_by_teacher(current_user.id, skip=skip, limit=limit)


@router.get("/libraries/{library_id}", response_model=DocumentLibraryWithFiles)
async def get_library(
    library_id: str,
    db: DBSession,
    current_user: TeacherUser
):
    """Chi tiết bộ tài liệu kèm danh sách file"""
    library_service = DocumentLibraryService(db)

    library = library_service.get_by_id_with_files(library_id)
    if not library:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy bộ tài liệu"
        )

    # Check ownership
    if library.teacher_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền truy cập bộ tài liệu này"
        )

    return library


@router.put("/libraries/{library_id}", response_model=DocumentLibraryResponse)
async def update_library(
    library_id: str,
    request: DocumentLibraryUpdate,
    db: DBSession,
    current_user: TeacherUser
):
    """Cập nhật thông tin bộ tài liệu"""
    library_service = DocumentLibraryService(db)

    # Check ownership
    if not library_service.is_owner(library_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền chỉnh sửa bộ tài liệu này"
        )

    data = {k: v for k, v in request.model_dump().items() if v is not None}
    library = library_service.update(library_id, data)

    if not library:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy bộ tài liệu"
        )

    db.commit()
    db.refresh(library)
    return library


@router.delete("/libraries/{library_id}")
async def delete_library(
    library_id: str,
    background_tasks: BackgroundTasks,
    db: DBSession,
    current_user: TeacherUser
):
    """
    Xóa bộ tài liệu và tất cả file.
    Đồng thời xóa graph tương ứng trong Neo4j.
    """
    library_service = DocumentLibraryService(db)

    # Check ownership
    if not library_service.is_owner(library_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền xóa bộ tài liệu này"
        )

    # Delete from database
    if not library_service.delete(library_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy bộ tài liệu"
        )

    db.commit()

    # Remove from graph in background
    background_tasks.add_task(remove_library_from_graph, library_id)

    return {"message": "Đã xóa bộ tài liệu thành công"}


# ==================== File Endpoints ====================

@router.post("/libraries/{library_id}/files", response_model=DocumentFileResponse, status_code=status.HTTP_201_CREATED)
async def upload_file(
    library_id: str,
    background_tasks: BackgroundTasks,
    db: DBSession,
    current_user: TeacherUser,
    file: UploadFile = File(...)
):
    """
    Upload file vào bộ tài liệu.
    File sẽ được lưu vào MinIO và tự động index vào graph.
    """
    library_service = DocumentLibraryService(db)
    file_service = DocumentFileService(db)

    # Check ownership
    if not library_service.is_owner(library_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền thêm file vào bộ tài liệu này"
        )

    # Validate file type
    allowed_types = ["application/pdf", "text/plain", "application/msword",
                     "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Loại file không được hỗ trợ. Chỉ chấp nhận: PDF, TXT, DOC, DOCX"
        )

    # Read file content
    file_content = await file.read()
    file_size = len(file_content)

    # Upload to MinIO
    try:
        file_url = await upload_to_minio(library_id, file.filename, file_content, file.content_type)
    except Exception as e:
        logger.error(f"Failed to upload file to MinIO: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Lỗi khi tải file lên storage"
        )

    # Create file record
    file_data = {
        "library_id": library_id,
        "file_name": file.filename,
        "file_type": file.content_type,
        "file_url": file_url,
        "file_size": file_size,
        "processing_status": "pending"
    }
    doc_file = file_service.create(file_data)
    db.commit()
    db.refresh(doc_file)

    # Index file in background
    background_tasks.add_task(
        index_file_to_graph,
        library_id=library_id,
        file_id=doc_file.id,
        file_name=file.filename,
        file_content=file_content.decode("utf-8", errors="ignore"),
        file_url=file_url
    )

    return doc_file


@router.get("/libraries/{library_id}/files", response_model=List[DocumentFileResponse])
async def list_files(
    library_id: str,
    db: DBSession,
    current_user: TeacherUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100)
):
    """Danh sách file trong bộ tài liệu"""
    library_service = DocumentLibraryService(db)
    file_service = DocumentFileService(db)

    # Check ownership
    if not library_service.is_owner(library_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền truy cập bộ tài liệu này"
        )

    return file_service.get_by_library(library_id, skip=skip, limit=limit)


@router.delete("/libraries/{library_id}/files/{file_id}")
async def delete_file(
    library_id: str,
    file_id: str,
    background_tasks: BackgroundTasks,
    db: DBSession,
    current_user: TeacherUser
):
    """
    Xóa file khỏi bộ tài liệu.
    Đồng thời xóa file khỏi MinIO và cập nhật graph.
    """
    library_service = DocumentLibraryService(db)
    file_service = DocumentFileService(db)

    # Check ownership
    if not library_service.is_owner(library_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền xóa file này"
        )

    # Get file info before deleting
    doc_file = file_service.get_by_id(file_id)
    if not doc_file or doc_file.library_id != library_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy file"
        )

    file_name = doc_file.file_name
    file_url = doc_file.file_url

    # Delete from database
    file_service.delete(file_id)
    db.commit()

    # Remove from MinIO and graph in background
    background_tasks.add_task(remove_file_from_storage, file_url)
    background_tasks.add_task(remove_file_from_graph, library_id, file_name)

    return {"message": "Đã xóa file thành công"}


# ==================== Query Endpoints ====================

@router.post("/libraries/{library_id}/query", response_model=DocumentQueryResponse)
async def query_library(
    library_id: str,
    request: DocumentQueryRequest,
    db: DBSession,
    current_user: TeacherUser
):
    """
    Truy vấn bộ tài liệu để lấy context phù hợp.
    Sử dụng GraphRAG để tìm kiếm ngữ nghĩa.
    """
    library_service = DocumentLibraryService(db)

    # Check ownership
    if not library_service.is_owner(library_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền truy cập bộ tài liệu này"
        )

    # Query graph
    try:
        from app.utils.rag.graph_rag import GraphRAGService
        rag_service = GraphRAGService()
        context = rag_service.query(
            query=request.query,
            library_id=library_id,
            top_k=request.top_k
        )

        return DocumentQueryResponse(
            query=request.query,
            context=context,
            library_id=library_id
        )
    except Exception as e:
        logger.error(f"Failed to query library {library_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Lỗi khi truy vấn bộ tài liệu"
        )


@router.get("/libraries/{library_id}/stats", response_model=DocumentLibraryStats)
async def get_library_stats(
    library_id: str,
    db: DBSession,
    current_user: TeacherUser
):
    """Thống kê bộ tài liệu (số documents, chunks trong graph)"""
    library_service = DocumentLibraryService(db)

    # Check ownership
    if not library_service.is_owner(library_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền truy cập bộ tài liệu này"
        )

    try:
        from app.utils.rag.graph_rag import GraphRAGService
        rag_service = GraphRAGService()
        stats = rag_service.get_library_stats(library_id)

        return DocumentLibraryStats(
            library_id=library_id,
            documents=stats.get("documents", 0),
            chunks=stats.get("chunks", 0)
        )
    except Exception as e:
        logger.error(f"Failed to get stats for library {library_id}: {e}")
        return DocumentLibraryStats(library_id=library_id, documents=0, chunks=0)


# ==================== Background Tasks ====================

async def upload_to_minio(library_id: str, file_name: str, file_content: bytes, content_type: str) -> str:
    """Upload file to MinIO and return URL"""
    import os
    from minio import Minio
    from io import BytesIO

    minio_client = Minio(
        os.environ.get("MINIO_ENDPOINT", "localhost:9000"),
        access_key=os.environ.get("MINIO_ACCESS_KEY", "minioadmin"),
        secret_key=os.environ.get("MINIO_SECRET_KEY", "minioadmin"),
        secure=os.environ.get("MINIO_SECURE", "false").lower() == "true"
    )

    bucket_name = os.environ.get("MINIO_BUCKET", "documents")

    # Ensure bucket exists
    if not minio_client.bucket_exists(bucket_name):
        minio_client.make_bucket(bucket_name)

    # Generate object path
    object_name = f"libraries/{library_id}/{file_name}"

    # Upload file
    minio_client.put_object(
        bucket_name,
        object_name,
        BytesIO(file_content),
        length=len(file_content),
        content_type=content_type
    )

    return f"{bucket_name}/{object_name}"


def remove_file_from_storage(file_url: str):
    """Remove file from MinIO storage"""
    try:
        import os
        from minio import Minio

        minio_client = Minio(
            os.environ.get("MINIO_ENDPOINT", "localhost:9000"),
            access_key=os.environ.get("MINIO_ACCESS_KEY", "minioadmin"),
            secret_key=os.environ.get("MINIO_SECRET_KEY", "minioadmin"),
            secure=os.environ.get("MINIO_SECURE", "false").lower() == "true"
        )

        # Parse URL to get bucket and object name
        parts = file_url.split("/", 1)
        if len(parts) == 2:
            bucket_name, object_name = parts
            minio_client.remove_object(bucket_name, object_name)
            logger.info(f"Removed file from MinIO: {file_url}")
    except Exception as e:
        logger.error(f"Failed to remove file from MinIO: {e}")


def index_file_to_graph(library_id: str, file_id: str, file_name: str, file_content: str, file_url: str):
    """Index file content to Neo4j graph"""
    try:
        from app.utils.rag.graph_rag import GraphRAGService
        from app.database import SessionLocal
        from app.services.documents.reference_file_service import DocumentFileService

        # Update status to processing
        db = SessionLocal()
        try:
            file_service = DocumentFileService(db)
            file_service.update_processing_status(file_id, "processing")
            db.commit()

            # Index to graph
            rag_service = GraphRAGService()
            result = rag_service.index_document(
                library_id=library_id,
                file_path=file_url,
                file_name=file_name,
                file_content=file_content
            )

            # Update status based on result
            if "error" in result:
                file_service.update_processing_status(file_id, "error", result["error"])
            else:
                file_service.update_processing_status(file_id, "indexed")

            db.commit()
            logger.info(f"Indexed file {file_name} to graph: {result}")
        finally:
            db.close()

    except Exception as e:
        logger.error(f"Failed to index file {file_name}: {e}")
        # Try to update error status
        try:
            db = SessionLocal()
            file_service = DocumentFileService(db)
            file_service.update_processing_status(file_id, "error", str(e))
            db.commit()
            db.close()
        except:
            pass


def remove_file_from_graph(library_id: str, file_name: str):
    """Remove file from Neo4j graph"""
    try:
        from app.utils.rag.graph_rag import GraphRAGService

        rag_service = GraphRAGService()
        rag_service.remove_document(library_id, file_name)
        logger.info(f"Removed file {file_name} from graph for library {library_id}")
    except Exception as e:
        logger.error(f"Failed to remove file from graph: {e}")


def remove_library_from_graph(library_id: str):
    """Remove entire library from Neo4j graph"""
    try:
        from app.utils.rag.graph_rag import GraphRAGService

        rag_service = GraphRAGService()
        rag_service.remove_library(library_id)
        logger.info(f"Removed library {library_id} from graph")
    except Exception as e:
        logger.error(f"Failed to remove library from graph: {e}")
