from __future__ import annotations
import sqlite3
import time
from typing import Any, Dict, List, Optional

SCHEMA_SQL = """
PRAGMA journal_mode=WAL;

CREATE TABLE IF NOT EXISTS documents (
  id TEXT PRIMARY KEY,
  title TEXT,
  url TEXT,
  content TEXT NOT NULL,
  created_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS chunks (
  id TEXT PRIMARY KEY,
  doc_id TEXT NOT NULL,
  chunk_index INTEGER NOT NULL,
  text TEXT NOT NULL,
  created_at REAL NOT NULL,
  FOREIGN KEY(doc_id) REFERENCES documents(id)
);

CREATE TABLE IF NOT EXISTS runs (
  id TEXT PRIMARY KEY,
  query TEXT NOT NULL,
  answer TEXT NOT NULL,
  confidence REAL NOT NULL,
  created_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS provenance (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  run_id TEXT NOT NULL,
  ts REAL NOT NULL,
  kind TEXT NOT NULL,
  payload_json TEXT NOT NULL
);
"""

class SqliteStore:
    def __init__(self, path: str) -> None:
        self.path = path
        self._init()

    def _conn(self) -> sqlite3.Connection:
        con = sqlite3.connect(self.path)
        con.row_factory = sqlite3.Row
        return con

    def _init(self) -> None:
        con = self._conn()
        try:
            con.executescript(SCHEMA_SQL)
            con.commit()
        finally:
            con.close()

    def upsert_document(self, doc_id: str, title: str, url: str, content: str) -> None:
        con = self._conn()
        try:
            con.execute(
                "INSERT INTO documents(id,title,url,content,created_at) VALUES(?,?,?,?,?) "
                "ON CONFLICT(id) DO UPDATE SET title=excluded.title,url=excluded.url,content=excluded.content",
                (doc_id, title, url, content, time.time()),
            )
            con.commit()
        finally:
            con.close()

    def insert_chunk(self, chunk_id: str, doc_id: str, chunk_index: int, text: str) -> None:
        con = self._conn()
        try:
            con.execute(
                "INSERT OR REPLACE INTO chunks(id,doc_id,chunk_index,text,created_at) VALUES(?,?,?,?,?)",
                (chunk_id, doc_id, chunk_index, text, time.time()),
            )
            con.commit()
        finally:
            con.close()

    def get_chunk(self, chunk_id: str) -> Optional[Dict[str, Any]]:
        con = self._conn()
        try:
            cur = con.execute("SELECT * FROM chunks WHERE id=?", (chunk_id,))
            row = cur.fetchone()
            return dict(row) if row else None
        finally:
            con.close()

    def insert_run(self, run_id: str, query: str, answer: str, confidence: float) -> None:
        con = self._conn()
        try:
            con.execute(
                "INSERT OR REPLACE INTO runs(id,query,answer,confidence,created_at) VALUES(?,?,?,?,?)",
                (run_id, query, answer, float(confidence), time.time()),
            )
            con.commit()
        finally:
            con.close()

    def insert_provenance(self, run_id: str, kind: str, payload_json: str, ts: Optional[float] = None) -> None:
        con = self._conn()
        try:
            con.execute(
                "INSERT INTO provenance(run_id,ts,kind,payload_json) VALUES(?,?,?,?)",
                (run_id, float(ts or time.time()), kind, payload_json),
            )
            con.commit()
        finally:
            con.close()
