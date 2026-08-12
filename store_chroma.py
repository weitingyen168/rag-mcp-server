"""Optional Chroma vector backend for semantic search.

Enable with ``RAG_BACKEND=chroma`` after ``pip install chromadb``. Chroma's
default embedding model is downloaded on first use.
"""
from __future__ import annotations

import config


class ChromaStore:
    def __init__(self, path=None):
        import chromadb  # imported lazily so the FTS backend needs no deps

        self.client = chromadb.PersistentClient(path=str(path or config.CHROMA_DIR))
        self.col = self.client.get_or_create_collection("docs")

    def clear(self) -> None:
        self.client.delete_collection("docs")
        self.col = self.client.get_or_create_collection("docs")

    def delete_path(self, path: str) -> None:
        self.col.delete(where={"path": path})

    def add(self, path: str, chunks: list[str]) -> None:
        if not chunks:
            return
        ids = [f"{path}::{i}" for i in range(len(chunks))]
        metas = [{"path": path, "chunk_index": i} for i in range(len(chunks))]
        self.col.add(ids=ids, documents=chunks, metadatas=metas)

    def search(self, query: str, k: int = 5) -> list[dict]:
        res = self.col.query(query_texts=[query], n_results=k)
        out: list[dict] = []
        ids = res.get("ids", [[]])[0]
        for i in range(len(ids)):
            meta = res["metadatas"][0][i]
            out.append(
                {
                    "path": meta.get("path"),
                    "chunk_index": meta.get("chunk_index"),
                    "content": res["documents"][0][i],
                    "score": res["distances"][0][i],
                }
            )
        return out

    def close(self) -> None:
        pass
