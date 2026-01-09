from collections import defaultdict
from typing import Dict, List

from transformers import pipeline

from .chunker import Chunk


def extract_entities(
    chunks: List[Chunk],
    model_name: str = "dslim/bert-base-NER",
    min_score: float = 0.5,
    max_entities_per_chunk: int = 5,
) -> List[dict]:
    """
    Run a lightweight NER model to extract entities from chunk text.
    Returns list of dicts: {chunk_id, name, label, score}
    """
    if not chunks:
        return []

    ner = pipeline("ner", model=model_name, aggregation_strategy="simple")
    results: List[dict] = []
    for chunk in chunks:
        raw_entities = ner(chunk.text)
        # Sort by score desc and keep top unique names
        raw_entities = sorted(raw_entities, key=lambda x: x.get("score", 0), reverse=True)
        seen = set()
        kept = 0
        for ent in raw_entities:
            name = ent.get("word") or ent.get("entity_group") or ""
            name = name.strip()
            if not name:
                continue
            if ent.get("score", 0) < min_score:
                continue
            key = name.lower()
            if key in seen:
                continue
            seen.add(key)
            results.append(
                {
                    "chunk_id": chunk.id,
                    "name": name,
                    "label": ent.get("entity_group", ent.get("entity", "")),
                    "score": float(ent.get("score", 0.0)),
                }
            )
            kept += 1
            if kept >= max_entities_per_chunk:
                break
    return results
