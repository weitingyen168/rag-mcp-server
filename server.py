"""MCP server exposing a `search` tool over the indexed documents.

Run (stdio transport, the default):
    python server.py

Register it with an MCP client using the snippet in the README.
"""
from __future__ import annotations

from mcp.server.fastmcp import FastMCP

import config
from store import get_store

mcp = FastMCP("rag-search")


@mcp.tool()
def search(query: str, top_k: int = config.DEFAULT_TOP_K) -> list[dict]:
    """Search the indexed documents and return the most relevant passages.

    Args:
        query: natural-language or keyword query.
        top_k: maximum number of passages to return.

    Returns:
        A list of {path, chunk_index, content, score} passages, best first.
    """
    store = get_store()
    try:
        return store.search(query, top_k)
    finally:
        store.close()


if __name__ == "__main__":
    mcp.run()
