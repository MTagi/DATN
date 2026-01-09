"""
Document Library Schemas
"""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


# Document Library Schemas
class DocumentLibraryBase(BaseModel):
    name: str
    description: Optional[str] = None


class DocumentLibraryCreate(DocumentLibraryBase):
    pass


class DocumentLibraryUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class DocumentLibraryResponse(DocumentLibraryBase):
    id: str
    teacher_id: str
    usersid: Optional[str] = None
    graph_status: str = "pending"
    graph_error: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Document File Schemas
class DocumentFileBase(BaseModel):
    file_name: str
    file_type: str
    file_url: str
    file_size: int
    description: Optional[str] = None


class DocumentFileCreate(DocumentFileBase):
    library_id: str


class DocumentFileResponse(DocumentFileBase):
    id: str
    library_id: str
    processing_status: str = "pending"
    processing_error: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Combined Response
class DocumentLibraryWithFiles(DocumentLibraryResponse):
    files: List[DocumentFileResponse] = []

    class Config:
        from_attributes = True


# Library Stats
class DocumentLibraryStats(BaseModel):
    library_id: str
    documents: int
    chunks: int


# Query Request/Response
class DocumentQueryRequest(BaseModel):
    query: str
    top_k: int = 5


class DocumentQueryResponse(BaseModel):
    query: str
    context: str
    library_id: str
