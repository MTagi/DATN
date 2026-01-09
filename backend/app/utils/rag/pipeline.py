from collections import defaultdict
from typing import Dict, List

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from .chunker import Chunk, chunk_text
from .config import IngestConfig
from .embeddings import Embedder
from .enrichment import extract_entities
from .graph import GraphWriter
from .loaders import Document, load_documents, path_to_id
from .state import read_state, write_state
import hashlib
from pathlib import Path


def create_chunks(documents: List[Document], chunk_size: int, chunk_overlap: int) -> List[Chunk]:
    chunks: List[Chunk] = []
    for doc in documents:
        text_chunks = chunk_text(doc.text, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        for idx, text in enumerate(text_chunks):
            chunk_id = f"{doc.id}::c{idx}"
            chunks.append(Chunk(id=chunk_id, doc_id=doc.id, text=text, order=idx))
    return chunks


def build_tag_map(chunks: List[Chunk], top_k: int = 3) -> Dict[str, List[str]]:
    if not chunks:
        return {}

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=5000)
    tfidf = vectorizer.fit_transform([chunk.text for chunk in chunks])
    feature_names = vectorizer.get_feature_names_out()

    tag_to_chunks: dict[str, set[str]] = defaultdict(set)
    for row_idx in range(tfidf.shape[0]):
        row = tfidf.getrow(row_idx)
        if row.nnz == 0:
            continue
        sorted_indices = row.data.argsort()[::-1]
        top_indices = row.indices[sorted_indices][:top_k]
        for idx in top_indices:
            token = feature_names[idx]
            if len(token) < 3:
                continue
            tag_to_chunks[token].add(chunks[row_idx].id)

    return {tag: sorted(ids) for tag, ids in tag_to_chunks.items()}


def build_chunk_tag_lookup(tag_to_chunks: Dict[str, List[str]]) -> Dict[str, List[str]]:
    chunk_tags: dict[str, list[str]] = defaultdict(list)
    for tag, chunk_ids in tag_to_chunks.items():
        for cid in chunk_ids:
            chunk_tags[cid].append(tag)
    return chunk_tags


def build_related_concept_edges(chunk_tags: Dict[str, List[str]], min_weight: int = 1) -> List[dict]:
    pair_weights: dict[tuple[str, str], int] = defaultdict(int)
    for tags in chunk_tags.values():
        unique_tags = sorted(set(tags))
        for i in range(len(unique_tags)):
            for j in range(i + 1, len(unique_tags)):
                pair_weights[(unique_tags[i], unique_tags[j])] += 1
    edges = [
        {"source": a, "target": b, "weight": w} for (a, b), w in pair_weights.items() if w >= min_weight
    ]
    return edges


def build_lesson_concept_rows(documents: List[Document], tag_to_chunks: Dict[str, List[str]]) -> List[dict]:
    doc_tag_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for tag, chunk_ids in tag_to_chunks.items():
        for cid in chunk_ids:
            doc_id = cid.split("::")[0]
            doc_tag_counts[doc_id][tag] += 1

    rows: list[dict] = []
    for doc in documents:
        lesson_id = f"lesson::{doc.id}"
        tag_counts = doc_tag_counts.get(doc.id, {})
        for tag, count in tag_counts.items():
            rows.append({"lesson_id": lesson_id, "concept": tag, "weight": count})
    return rows


def build_resource_concept_rows(documents: List[Document], tag_to_chunks: Dict[str, List[str]]) -> List[dict]:
    doc_tag_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for tag, chunk_ids in tag_to_chunks.items():
        for cid in chunk_ids:
            doc_id = cid.split("::")[0]
            doc_tag_counts[doc_id][tag] += 1

    rows: list[dict] = []
    for doc in documents:
        resource_id = f"resource::{doc.id}"
        tag_counts = doc_tag_counts.get(doc.id, {})
        for tag, count in tag_counts.items():
            rows.append({"resource_id": resource_id, "concept": tag, "weight": count})
    return rows


def build_similarity_edges(
    chunks: List[Chunk],
    embeddings: List[List[float]],
    top_k: int = 3,
    threshold: float = 0.55,
) -> List[dict]:
    if len(chunks) < 2:
        return []

    matrix = np.array(embeddings, dtype=np.float32)
    norms = np.linalg.norm(matrix, axis=1, keepdims=True) + 1e-10
    normalized = matrix / norms
    sim = normalized @ normalized.T

    edges: list[dict] = []
    for i, row in enumerate(sim):
        # skip self (row[i]) and already-visited pairs (j > i)
        top_indices = np.argsort(-row)
        added = 0
        for j in top_indices:
            if j == i:
                continue
            if row[j] < threshold:
                break
            if j < i:
                # avoid duplicates; only keep i < j
                continue
            edges.append({"source": chunks[i].id, "target": chunks[j].id, "score": float(row[j])})
            added += 1
            if added >= top_k:
                break
    return edges


def build_sequence_edges(chunks: List[Chunk]) -> List[dict]:
    by_doc: dict[str, list[Chunk]] = defaultdict(list)
    for c in chunks:
        by_doc[c.doc_id].append(c)

    edges: list[dict] = []
    for doc_id, arr in by_doc.items():
        arr.sort(key=lambda c: c.order)
        for i in range(len(arr) - 1):
            edges.append({"source": arr[i].id, "target": arr[i + 1].id, "gap": arr[i + 1].order - arr[i].order})
    return edges


def build_doc_tag_rows(tag_to_chunks: Dict[str, List[str]]) -> List[dict]:
    doc_tag_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for tag, chunk_ids in tag_to_chunks.items():
        for cid in chunk_ids:
            doc_id = cid.split("::")[0]
            doc_tag_counts[doc_id][tag] += 1

    rows: list[dict] = []
    for doc_id, tags in doc_tag_counts.items():
        for tag, count in tags.items():
            rows.append({"doc_id": doc_id, "tag": tag, "count": count})
    return rows


def ingest_corpus(config: IngestConfig) -> dict:
    documents = load_documents(config.source_dir)

    # Compute manifest for change detection
    manifest = {str(doc.path): hashlib.sha1(doc.text.encode("utf-8")).hexdigest() for doc in documents}
    prev_manifest: dict[str, str] = {}
    removed_doc_ids: list[str] = []
    if config.state_path:
        state_path = Path(config.state_path)
        prev_manifest = read_state(state_path)
        removed_paths = set(prev_manifest.keys()) - set(manifest.keys())
        removed_doc_ids = [path_to_id(Path(p)) for p in removed_paths]
    chunks = create_chunks(documents, chunk_size=config.chunk_size, chunk_overlap=config.chunk_overlap)

    embedder = Embedder(config.embedding_model)
    embeddings = embedder.embed_texts([chunk.text for chunk in chunks])
    for chunk, embedding in zip(chunks, embeddings):
        chunk.embedding = embedding

    tag_map = build_tag_map(chunks, top_k=config.top_k_tags)
    entity_links: list[dict] = []
    if config.enable_ner:
        entity_links = extract_entities(
            chunks,
            model_name=config.ner_model,
        )
    chunk_tags = build_chunk_tag_lookup(tag_map)
    similarity_edges = build_similarity_edges(
        chunks,
        embeddings,
        top_k=config.similarity_top_k,
        threshold=config.similarity_threshold,
    )
    sequence_edges = build_sequence_edges(chunks)
    doc_tag_rows = build_doc_tag_rows(tag_map)
    related_concept_edges = build_related_concept_edges(chunk_tags)
    lesson_concept_rows = build_lesson_concept_rows(documents, tag_map)
    resource_concept_rows = build_resource_concept_rows(documents, tag_map)

    writer = GraphWriter(
        uri=config.neo4j_uri,
        user=config.neo4j_user,
        password=config.neo4j_password,
        database=config.neo4j_database,
    )
    writer.ensure_indexes(embedder.dimension)
    writer.delete_documents(removed_doc_ids)
    subject_id = f"subject::{config.subject_name}"
    chapter_id = f"{subject_id}::chapter::0"
    writer.write_subject({"id": subject_id, "name": config.subject_name})
    writer.write_chapters([{"id": chapter_id, "name": config.default_chapter_name, "order": 0, "subject_id": subject_id}])

    lessons = []
    resources = []
    for idx, doc in enumerate(documents):
        lesson_id = f"lesson::{doc.id}"
        resource_id = f"resource::{doc.id}"
        lessons.append({"id": lesson_id, "name": doc.name, "order": idx, "chapter_id": chapter_id})
        resources.append(
            {"id": resource_id, "name": doc.name, "path": str(doc.path), "type": doc.path.suffix, "lesson_id": lesson_id}
        )

    writer.write_documents(documents)
    writer.write_chunks(chunks)
    writer.write_lessons(lessons)
    writer.write_resources(resources)
    writer.write_tags(tag_map)
    writer.write_entities(entity_links)
    writer.write_doc_tags(doc_tag_rows)
    writer.write_sequence_edges(sequence_edges)
    writer.write_concepts([{"name": t} for t in tag_map.keys()])
    writer.write_teaches(lesson_concept_rows)
    writer.write_explains(resource_concept_rows)
    writer.write_related_concepts(related_concept_edges)
    writer.write_similarities(similarity_edges)
    writer.prune_orphans()
    writer.close()

    if config.state_path:
        write_state(Path(config.state_path), manifest)

    return {
        "documents": len(documents),
        "chunks": len(chunks),
        "tags": len(tag_map),
        "entities": len(entity_links),
        "doc_tag_relations": len(doc_tag_rows),
        "sequence_edges": len(sequence_edges),
        "similarity_edges": len(similarity_edges),
        "concepts": len(tag_map),
        "teaches_relations": len(lesson_concept_rows),
        "explains_relations": len(resource_concept_rows),
        "related_concept_edges": len(related_concept_edges),
    }
