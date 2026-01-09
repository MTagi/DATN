from typing import List

from typing import Dict, List

from .config import QueryConfig
from .embeddings import Embedder
from .graph import GraphWriter


def _normalize_scores(rows: List[dict], key: str) -> Dict[str, float]:
    if not rows:
        return {}
    max_score = max(r[key] for r in rows) or 1.0
    return {r["chunk_id"]: r[key] / max_score for r in rows}


def _merge_results(
    vec_rows: List[dict],
    text_rows: List[dict],
    alpha: float,
    top_k: int,
) -> List[dict]:
    vec_norm = _normalize_scores(vec_rows, "score")
    text_norm = _normalize_scores(text_rows, "score")

    merged: Dict[str, dict] = {}
    for r in vec_rows:
        merged[r["chunk_id"]] = r | {"_vec_score": vec_norm.get(r["chunk_id"], 0.0), "_text_score": 0.0}
    for r in text_rows:
        if r["chunk_id"] in merged:
            merged[r["chunk_id"]]["_text_score"] = text_norm.get(r["chunk_id"], 0.0)
        else:
            merged[r["chunk_id"]] = r | {"_vec_score": 0.0, "_text_score": text_norm.get(r["chunk_id"], 0.0)}

    for r in merged.values():
        r["hybrid_score"] = alpha * r["_vec_score"] + (1 - alpha) * r["_text_score"]

    fused = sorted(merged.values(), key=lambda x: x["hybrid_score"], reverse=True)
    return fused[:top_k]


def retrieve(question: str, config: QueryConfig) -> List[dict]:
    embedder = Embedder(config.embedding_model)
    embedding = embedder.embed_texts([question])[0]
    writer = GraphWriter(
        uri=config.neo4j_uri,
        user=config.neo4j_user,
        password=config.neo4j_password,
        database=config.neo4j_database,
    )
    if config.use_hybrid:
        vec_rows = writer.query_by_embedding(embedding, top_k=config.top_k)
        text_rows = writer.query_fulltext(question, top_k=config.bm25_top_k)
        results = _merge_results(vec_rows, text_rows, alpha=config.hybrid_alpha, top_k=config.top_k)
    else:
        results = writer.query_by_embedding(embedding, top_k=config.top_k)
    writer.close()
    return results
