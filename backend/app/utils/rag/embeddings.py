from pathlib import Path
from typing import Iterable, List, Optional

from pyvi.ViTokenizer import tokenize
from sentence_transformers import SentenceTransformer

DEFAULT_MODEL_PATH = Path(__file__).resolve().parents[3] / "models" / "vietnamese-embedding"


class Embedder:
    """Thin wrapper around SentenceTransformer so the model is loaded once."""

    def __init__(self, model_name: Optional[str] = None):
        self.model_name = model_name or str(DEFAULT_MODEL_PATH)
        self.embed = SentenceTransformer(self.model_name)
        self.model = self.embed

    def embed_texts(self, texts: Iterable[str]) -> List[List[float]]:
        text_list = list(texts)
        tokenized = [tokenize(text) for text in text_list]
        embeddings = self.embed.encode(tokenized, convert_to_numpy=True)
        return [embedding.tolist() for embedding in embeddings]

    def embed_query(self, query: str) -> List[float]:
        return self.embed_texts([query])[0]

    @property
    def dimension(self) -> int:
        return self.embed.get_sentence_embedding_dimension()
