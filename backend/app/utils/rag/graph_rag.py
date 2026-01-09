"""
GraphRAG Service
High-level service for managing document libraries with GraphRAG
Each library corresponds to a subgraph in Neo4j, prefixed by library_id
"""
import os
import logging
import tempfile
from typing import List, Dict, Any, Optional
from pathlib import Path

from .config import IngestConfig, QueryConfig
from .embeddings import Embedder
from .graph import GraphWriter
from .loaders import Document, load_documents, read_document
from .chunker import Chunk, chunk_text as chunk_text_fn
from .pipeline import (
    create_chunks,
    build_tag_map,
    build_chunk_tag_lookup,
    build_similarity_edges,
    build_sequence_edges,
    build_doc_tag_rows,
)

logger = logging.getLogger(__name__)


class GraphRAGService:
    """
    Service for managing GraphRAG operations per document library.
    Each library gets its own namespace in Neo4j prefixed by library_id.
    """

    def __init__(
        self,
        neo4j_uri: Optional[str] = None,
        neo4j_user: Optional[str] = None,
        neo4j_password: Optional[str] = None,
        neo4j_database: str = "neo4j",
        embedding_model: str = "paraphrase-multilingual-MiniLM-L12-v2"
    ):
        self.neo4j_uri = neo4j_uri or os.environ.get("NEO4J_URI", "bolt://localhost:7687")
        self.neo4j_user = neo4j_user or os.environ.get("NEO4J_USER", "neo4j")
        self.neo4j_password = neo4j_password or os.environ.get("NEO4J_PASSWORD", "neo4jpassword")
        self.neo4j_database = neo4j_database
        self.embedding_model = embedding_model
        self._embedder = None

    def _get_embedder(self) -> Embedder:
        if self._embedder is None:
            self._embedder = Embedder(self.embedding_model)
        return self._embedder

    def _get_writer(self) -> GraphWriter:
        return GraphWriter(
            uri=self.neo4j_uri,
            user=self.neo4j_user,
            password=self.neo4j_password,
            database=self.neo4j_database
        )

    def _prefix_id(self, library_id: str, doc_id: str) -> str:
        """Prefix document ID with library ID for namespace isolation"""
        return f"lib:{library_id}::{doc_id}"

    def index_document(
        self,
        library_id: str,
        file_path: str,
        file_name: str,
        file_content: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Index a single document into the graph for a specific library.

        Args:
            library_id: Library ID (used as namespace prefix)
            file_path: Path to the file or URL
            file_name: Original file name
            file_content: Optional pre-loaded content

        Returns:
            Dict with indexing statistics
        """
        try:
            # Load document content
            if file_content:
                text = file_content
            else:
                doc = read_document(Path(file_path))
                text = doc.text if doc else ""

            if not text:
                return {"error": "Could not read document content", "chunks": 0}

            # Create document with prefixed ID
            doc_id = self._prefix_id(library_id, file_name)
            document = Document(id=doc_id, name=file_name, path=Path(file_path), text=text)

            # Create chunks
            text_chunks = chunk_text_fn(text, chunk_size=6, chunk_overlap=1)
            chunks = []
            for idx, chunk_text in enumerate(text_chunks):
                chunk_id = f"{doc_id}::c{idx}"
                chunks.append(Chunk(id=chunk_id, doc_id=doc_id, text=chunk_text, order=idx))

            if not chunks:
                return {"error": "No chunks created", "chunks": 0}

            # Generate embeddings
            embedder = self._get_embedder()
            embeddings = embedder.embed_texts([c.text for c in chunks])
            for chunk, embedding in zip(chunks, embeddings):
                chunk.embedding = embedding

            # Build graph structures
            tag_map = build_tag_map(chunks, top_k=3)
            similarity_edges = build_similarity_edges(chunks, embeddings, top_k=3, threshold=0.55)
            sequence_edges = build_sequence_edges(chunks)
            doc_tag_rows = build_doc_tag_rows(tag_map)

            # Write to Neo4j
            writer = self._get_writer()
            try:
                writer.ensure_indexes(embedder.dimension)
                writer.write_documents([document])
                writer.write_chunks(chunks)
                writer.write_tags(tag_map)
                writer.write_doc_tags(doc_tag_rows)
                writer.write_sequence_edges(sequence_edges)
                writer.write_similarities(similarity_edges)
            finally:
                writer.close()

            return {
                "document_id": doc_id,
                "chunks": len(chunks),
                "tags": len(tag_map),
                "similarity_edges": len(similarity_edges)
            }

        except Exception as e:
            logger.error(f"Failed to index document {file_name}: {e}")
            return {"error": str(e), "chunks": 0}

    def remove_document(self, library_id: str, file_name: str) -> bool:
        """
        Remove a document and its chunks from the graph.

        Args:
            library_id: Library ID
            file_name: File name to remove

        Returns:
            True if successful
        """
        try:
            doc_id = self._prefix_id(library_id, file_name)
            writer = self._get_writer()
            try:
                writer.delete_documents([doc_id])
                writer.prune_orphans()
            finally:
                writer.close()
            return True
        except Exception as e:
            logger.error(f"Failed to remove document {file_name}: {e}")
            return False

    def remove_library(self, library_id: str) -> bool:
        """
        Remove all documents for a library from the graph.

        Args:
            library_id: Library ID to remove

        Returns:
            True if successful
        """
        try:
            writer = self._get_writer()
            try:
                # Delete all documents with library prefix
                with writer.driver.session(database=writer.database) as session:
                    session.run(
                        """
                        MATCH (d:Document)
                        WHERE d.id STARTS WITH $prefix
                        DETACH DELETE d
                        """,
                        prefix=f"lib:{library_id}::"
                    )
                    session.run(
                        """
                        MATCH (c:Chunk)
                        WHERE c.id STARTS WITH $prefix
                        DETACH DELETE c
                        """,
                        prefix=f"lib:{library_id}::"
                    )
                writer.prune_orphans()
            finally:
                writer.close()
            return True
        except Exception as e:
            logger.error(f"Failed to remove library {library_id}: {e}")
            return False

    def query(
        self,
        query: str,
        library_id: Optional[str] = None,
        top_k: int = 5,
        use_hybrid: bool = True
    ) -> str:
        """
        Query the graph for relevant content.

        Args:
            query: Query string
            library_id: Optional library ID to filter results
            top_k: Number of results to return

        Returns:
            Concatenated relevant text chunks
        """
        try:
            embedder = self._get_embedder()
            embedding = embedder.embed_texts([query])[0]

            writer = self._get_writer()
            try:
                # Query with optional library filter
                if library_id:
                    results = self._query_by_library(writer, embedding, library_id, top_k)
                else:
                    results = writer.query_by_embedding(embedding, top_k=top_k)

                if not results:
                    return ""

                # Combine text from results
                texts = [r.get("text", "") for r in results if r.get("text")]
                return "\n\n".join(texts)

            finally:
                writer.close()

        except Exception as e:
            logger.error(f"Failed to query: {e}")
            return ""

    def _query_by_library(
        self,
        writer: GraphWriter,
        embedding: List[float],
        library_id: str,
        top_k: int
    ) -> List[Dict[str, Any]]:
        """Query chunks filtered by library ID prefix"""
        try:
            with writer.driver.session(database=writer.database) as session:
                result = session.run(
                    """
                    CALL db.index.vector.queryNodes('chunk_embeddings', $top_k * 2, $embedding)
                    YIELD node, score
                    WHERE node.id STARTS WITH $prefix
                    RETURN node.id AS chunk_id, node.text AS text, score
                    ORDER BY score DESC
                    LIMIT $top_k
                    """,
                    embedding=embedding,
                    prefix=f"lib:{library_id}::",
                    top_k=top_k
                )
                return [dict(record) for record in result]
        except Exception as e:
            logger.warning(f"Query by library failed: {e}")
            return []

    def get_library_stats(self, library_id: str) -> Dict[str, int]:
        """Get statistics for a library's graph"""
        try:
            writer = self._get_writer()
            try:
                with writer.driver.session(database=writer.database) as session:
                    doc_result = session.run(
                        """
                        MATCH (d:Document)
                        WHERE d.id STARTS WITH $prefix
                        RETURN count(d) as count
                        """,
                        prefix=f"lib:{library_id}::"
                    )
                    doc_count = doc_result.single()["count"]

                    chunk_result = session.run(
                        """
                        MATCH (c:Chunk)
                        WHERE c.id STARTS WITH $prefix
                        RETURN count(c) as count
                        """,
                        prefix=f"lib:{library_id}::"
                    )
                    chunk_count = chunk_result.single()["count"]

                return {"documents": doc_count, "chunks": chunk_count}
            finally:
                writer.close()
        except Exception as e:
            logger.error(f"Failed to get library stats: {e}")
            return {"documents": 0, "chunks": 0}
