from __future__ import annotations
import hashlib
from typing import Any, Dict, List
from sciforgeai.schemas import Citation
from sciforgeai.storage.db import SqliteStore
from sciforgeai.storage.vectordb import VectorIndex

def stable_id(*parts: str) -> str:
    h = hashlib.sha256("::".join(parts).encode("utf-8")).hexdigest()
    return h[:24]

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 140) -> List[str]:
    t = (text or "").strip()
    if not t:
        return []
    out: List[str] = []
    i = 0
    while i < len(t):
        out.append(t[i:i+chunk_size])
        i += max(chunk_size - overlap, 1)
    return out

class RAG:
    def __init__(self, store: SqliteStore, index: VectorIndex) -> None:
        self.store = store
        self.index = index

    def ingest_document(self, doc_id: str, title: str, url: str, content: str) -> None:
        self.store.upsert_document(doc_id, title, url, content)
        for j, c in enumerate(chunk_text(content)):
            cid = stable_id(doc_id, str(j))
            self.store.insert_chunk(cid, doc_id, j, c)
            self.index.upsert(cid, c, {"doc_id": doc_id, "title": title, "url": url, "chunk_index": j})

    def search(self, query: str, k: int = 6) -> List[Citation]:
        hits = self.index.query(query, k=k)
        out: List[Citation] = []
        for cid, score, meta in hits:
            chunk = self.store.get_chunk(cid)
            text = chunk["text"] if chunk else ""
            snippet = (text[:260] + "…") if len(text) > 260 else text
            out.append(Citation(
                source_id=cid,
                title=str(meta.get("title","")),
                url=str(meta.get("url","")),
                snippet=snippet,
                score=float(score),
            ))
        return out
