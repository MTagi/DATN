import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class IngestConfig:
    """Configuration for ingesting documents into Neo4j."""

    source_dir: Path
    neo4j_uri: str
    neo4j_user: str
    neo4j_password: str
    neo4j_database: str = "neo4j"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    # Passage-aware chunking: number of sentences per chunk + overlap
    chunk_size: int = 6
    chunk_overlap: int = 1
    top_k_tags: int = 3
    similarity_top_k: int = 3
    similarity_threshold: float = 0.55
    enable_ner: bool = True
    ner_model: str = "dslim/bert-base-NER"
    subject_name: str = "Sample Subject"
    default_chapter_name: str = "General"
    state_path: str | None = ".rag_state.json"

    @classmethod
    def from_env(cls, source_dir: Optional[str] = None) -> "IngestConfig":
        base = Path(source_dir) if source_dir else Path(os.environ.get("SOURCE_DIR", "data/sample_course"))
        return cls(
            source_dir=base,
            neo4j_uri=os.environ.get("NEO4J_URI", "bolt://localhost:7687"),
            neo4j_user=os.environ.get("NEO4J_USER", "neo4j"),
            neo4j_password=os.environ.get("NEO4J_PASSWORD", "password"),
            neo4j_database=os.environ.get("NEO4J_DATABASE", "neo4j"),
            embedding_model=os.environ.get("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"),
            chunk_size=int(os.environ.get("CHUNK_SIZE", 6)),
            chunk_overlap=int(os.environ.get("CHUNK_OVERLAP", 1)),
            top_k_tags=int(os.environ.get("TOP_K_TAGS", 3)),
            similarity_top_k=int(os.environ.get("SIMILARITY_TOP_K", 3)),
            similarity_threshold=float(os.environ.get("SIMILARITY_THRESHOLD", 0.55)),
            enable_ner=os.environ.get("ENABLE_NER", "true").lower() == "true",
            ner_model=os.environ.get("NER_MODEL", "dslim/bert-base-NER"),
            subject_name=os.environ.get("SUBJECT_NAME", "Sample Subject"),
            default_chapter_name=os.environ.get("DEFAULT_CHAPTER_NAME", "General"),
            state_path=os.environ.get("STATE_PATH", ".rag_state.json"),
        )


@dataclass
class QueryConfig:
    """Configuration for querying the Neo4j graph."""

    neo4j_uri: str
    neo4j_user: str
    neo4j_password: str
    neo4j_database: str = "neo4j"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    top_k: int = 5
    use_hybrid: bool = False
    hybrid_alpha: float = 0.6  # weight for vector score
    bm25_top_k: int = 5

    @classmethod
    def from_env(cls) -> "QueryConfig":
        return cls(
            neo4j_uri=os.environ.get("NEO4J_URI", "bolt://localhost:7687"),
            neo4j_user=os.environ.get("NEO4J_USER", "neo4j"),
            neo4j_password=os.environ.get("NEO4J_PASSWORD", "password"),
            neo4j_database=os.environ.get("NEO4J_DATABASE", "neo4j"),
            embedding_model=os.environ.get("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"),
            top_k=int(os.environ.get("TOP_K_RESULTS", 5)),
            use_hybrid=os.environ.get("USE_HYBRID", "false").lower() == "true",
            hybrid_alpha=float(os.environ.get("HYBRID_ALPHA", 0.6)),
            bm25_top_k=int(os.environ.get("BM25_TOP_K", 5)),
        )
