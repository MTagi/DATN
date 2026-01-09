# RAG (Retrieval-Augmented Generation) Infrastructure Module

## Overview
Graph-based RAG pipeline for course documents using Neo4j. This module provides document ingestion, chunking, graph construction, and semantic search capabilities.

## Features
- **Document Loading**: PDF, DOCX, images (OCR)
- **Chunking**: Intelligent text chunking with overlap
- **Entity Extraction**: Extract entities and relationships
- **Graph Storage**: Neo4j graph database
- **Semantic Search**: Vector embeddings for retrieval
- **Query Interface**: Retrieve relevant context for questions

## Architecture

```
app/infrastructure/rag/
├── __init__.py         # Module exports
├── config.py           # Configuration (IngestConfig, QueryConfig)
├── pipeline.py         # Ingestion pipeline
├── query.py            # Query/retrieval interface
├── graph.py            # Neo4j graph operations
├── chunker.py          # Text chunking logic
├── loaders.py          # Document loaders
├── embeddings.py       # Embedding generation
├── enrichment.py       # Entity extraction
└── state.py            # State management
```

## Usage

### Document Ingestion

```python
from app.infrastructure.rag.config import IngestConfig
from app.infrastructure.rag.pipeline import ingest_corpus

# Configure ingestion
config = IngestConfig(
    neo4j_uri="bolt://localhost:7687",
    neo4j_user="neo4j",
    neo4j_password="password",
    embedding_model="sentence-transformers/all-MiniLM-L6-v2",
    chunk_size=500,
    chunk_overlap=50
)

# Ingest documents
corpus_path = "/path/to/documents"
ingest_corpus(corpus_path, config)
```

### Querying

```python
from app.infrastructure.rag.config import QueryConfig
from app.infrastructure.rag.query import retrieve

# Configure query
config = QueryConfig(
    neo4j_uri="bolt://localhost:7687",
    neo4j_user="neo4j",
    neo4j_password="password",
    embedding_model="sentence-transformers/all-MiniLM-L6-v2",
    top_k=5
)

# Retrieve relevant chunks
question = "What is machine learning?"
results = retrieve(question, config)

for chunk in results:
    print(f"Score: {chunk['score']}")
    print(f"Text: {chunk['text']}")
```

### Integration with RAG Service

The main integration point is through `app.domain.ai.services.rag_service.py`:

```python
from app.domain.ai.services.rag_service import (
    extract_text_from_file,
    build_graph_rag_index,
    query_graph_rag
)

# Extract text from various formats
text = extract_text_from_file("document.pdf")

# Build RAG index
build_graph_rag_index(
    corpus_path="/data/references/dataset_123",
    neo4j_uri="bolt://localhost:7687"
)

# Query the index
results = query_graph_rag(
    question="Explain neural networks",
    neo4j_uri="bolt://localhost:7687"
)
```

## Configuration

### Environment Variables

```bash
# Neo4j connection
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password

# Embedding model
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Chunking parameters
CHUNK_SIZE=500
CHUNK_OVERLAP=50
```

### IngestConfig

```python
@dataclass
class IngestConfig:
    neo4j_uri: str
    neo4j_user: str
    neo4j_password: str
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    chunk_size: int = 500
    chunk_overlap: int = 50
```

### QueryConfig

```python
@dataclass
class QueryConfig:
    neo4j_uri: str
    neo4j_user: str
    neo4j_password: str
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    top_k: int = 5
```

## Dependencies

```bash
# Core dependencies
neo4j>=5.22.0
sentence-transformers>=3.0.0
scikit-learn>=1.4.0

# Document processing
pypdf>=4.0.0
python-docx>=1.1.0

# OCR (optional)
pytesseract
opencv-python
pillow
```

## Graph Schema

The RAG pipeline creates the following graph structure in Neo4j:

```
(Document)-[:HAS_CHUNK]->(Chunk)
(Chunk)-[:HAS_ENTITY]->(Entity)
(Entity)-[:RELATED_TO]->(Entity)
(Chunk {text, embedding, index})
```

## Migration Notes

This module was previously located at `backend/RAG/src/rag/` (as a git submodule) and has been moved to `app/infrastructure/rag/` to follow Clean Architecture principles.

**Old imports:**
```python
from rag.config import IngestConfig  # ❌ Old
from rag.pipeline import ingest_corpus  # ❌ Old
```

**New imports:**
```python
from app.infrastructure.rag.config import IngestConfig  # ✅ New
from app.infrastructure.rag.pipeline import ingest_corpus  # ✅ New
```

## CLI Usage

The module includes a CLI tool for testing:

```bash
# Ingest documents
python -m app.infrastructure.rag.cli ingest /path/to/corpus

# Query
python -m app.infrastructure.rag.cli query "What is machine learning?"
```

## Performance Considerations

- **Chunking**: Larger chunks = better context, but slower search
- **Embedding Model**: Smaller models are faster but less accurate
- **Top-K**: Higher values return more results but slower queries
- **Neo4j**: Index text and embedding fields for faster queries

## Troubleshooting

### Neo4j Connection Errors
```python
# Verify Neo4j is running
docker ps | grep neo4j

# Check connection
from neo4j import GraphDatabase
driver = GraphDatabase.driver(uri, auth=(user, password))
driver.verify_connectivity()
```

### Embedding Errors
```python
# Download model manually
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('all-MiniLM-L6-v2')
```

### OCR Issues
```bash
# Install Tesseract
sudo apt-get install tesseract-ocr
```
