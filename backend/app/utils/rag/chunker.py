import re
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Chunk:
    id: str
    doc_id: str
    text: str
    order: int
    embedding: Optional[List[float]] = None


def _split_paragraphs(text: str) -> List[str]:
    # Split on blank lines; keep non-empty paragraphs
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def _split_sentences(paragraph: str) -> List[str]:
    # Lightweight sentence splitter; not perfect but avoids heavy deps
    parts = re.split(r"(?<=[.!?])\s+", paragraph)
    return [p.strip() for p in parts if p.strip()]


def chunk_text(text: str, chunk_size: int = 6, chunk_overlap: int = 1) -> List[str]:
    """
    Passage-aware chunking: combine sentences (respect paragraph breaks) into
    fixed-size sentence windows with overlap.
    chunk_size/chunk_overlap are in sentences, not words.
    """
    paragraphs = _split_paragraphs(text)
    sentences: List[str] = []
    for para in paragraphs:
        sentences.extend(_split_sentences(para))

    if not sentences:
        return []

    chunks: List[str] = []
    i = 0
    while i < len(sentences):
        window = sentences[i : i + chunk_size]
        chunks.append(" ".join(window))
        if i + chunk_size >= len(sentences):
            break
        step = chunk_size - chunk_overlap if chunk_overlap < chunk_size else 1
        i += step
    return chunks
