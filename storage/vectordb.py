from __future__ import annotations
import hashlib
import math
from typing import Any, Dict, List, Protocol, Tuple

def cosine(a: List[float], b: List[float]) -> float:
    return sum(x * y for x, y in zip(a, b))

class VectorIndex(Protocol):
    def upsert(self, chunk_id: str, text: str, meta: Dict[str, Any]) -> None: ...
    def query(self, q: str, k: int = 6) -> List[Tuple[str, float, Dict[str, Any]]]: ...

class Embedder:
    """
    sentence-transformers if installed; otherwise deterministic hashed vector.
    """
    def __init__(self, model: str) -> None:
        self.model_name = model
        self._model = None
        try:
            from sentence_transformers import SentenceTransformer  # type: ignore
            self._model = SentenceTransformer(model)
        except Exception:
            self._model = None

    def embed(self, texts: List[str]) -> List[List[float]]:
        if self._model is not None:
            vecs = self._model.encode(texts, normalize_embeddings=True)
            return [v.tolist() for v in vecs]

        dim = 384
        out: List[List[float]] = []
        for t in texts:
            v = [0.0] * dim
            for tok in (t or "").lower().split():
                idx = int(hashlib.md5(tok.encode("utf-8")).hexdigest(), 16) % dim
                v[idx] += 1.0
            norm = math.sqrt(sum(x * x for x in v)) or 1.0
            out.append([x / norm for x in v])
        return out

class InMemoryVectorIndex:
    def __init__(self, embedder: Embedder) -> None:
        self.embedder = embedder
        self.vectors: Dict[str, List[float]] = {}
        self.meta: Dict[str, Dict[str, Any]] = {}

    def upsert(self, chunk_id: str, text: str, meta: Dict[str, Any]) -> None:
        self.vectors[chunk_id] = self.embedder.embed([text])[0]
        self.meta[chunk_id] = meta

    def query(self, q: str, k: int = 6) -> List[Tuple[str, float, Dict[str, Any]]]:
        qv = self.embedder.embed([q])[0]
        scored: List[Tuple[str, float, Dict[str, Any]]] = []
        for cid, v in self.vectors.items():
            scored.append((cid, cosine(qv, v), self.meta.get(cid, {})))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:k]
