"""Storage backends. Default is SQLite FTS5 (stdlib only)."""
from __future__ import annotations

import sqlite3

import config


class FtsStore:
    """Keyword search over document chunks using SQLite FTS5."""

    def __init__(self, path=None):
        self.conn = sqlite3.connect(str(path or config.DB_PATH))
        self.conn.execute(
            "CREATE VIRTUAL TABLE IF NOT EXISTS docs "
            "USING fts5(path, chunk_index UNINDEXED, content)"
        )
        self.conn.commit()

    def clear(self) -> None:
        self.conn.execute("DELETE FROM docs")
        self.conn.commit()

    def delete_path(self, path: str) -> None:
        self.conn.execute("DELETE FROM docs WHERE path = ?", (path,))
        self.conn.commit()

    def add(self, path: str, chunks: list[str]) -> None:
        self.conn.executemany(
            "INSERT INTO docs(path, chunk_index, content) VALUES (?, ?, ?)",
            [(path, i, c) for i, c in enumerate(chunks)],
        )
        self.conn.commit()

    def search(self, query: str, k: int = 5) -> list[dict]:
        # Quote each term so punctuation can't break FTS5 MATCH syntax.
        terms = [t for t in query.replace('"', " ").split() if t]
        if not terms:
            return []
        # Match any term, not all of them: a full question ("how does the dino
        # float") rarely has every word in one chunk. BM25 ranks the best first.
        match = " OR ".join(f'"{t}"' for t in terms)
        cur = self.conn.execute(
            "SELECT path, chunk_index, content, bm25(docs) AS score "
            "FROM docs WHERE docs MATCH ? ORDER BY score LIMIT ?",
            (match, k),
        )
        return [
            {"path": r[0], "chunk_index": r[1], "content": r[2], "score": r[3]}
            for r in cur.fetchall()
        ]

    def close(self) -> None:
        self.conn.close()


def get_store():
    """Return the store selected by ``config.BACKEND``."""
    if config.BACKEND == "chroma":
        from store_chroma import ChromaStore

        return ChromaStore()
    return FtsStore()
