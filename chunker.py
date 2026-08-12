"""Split text into overlapping, word-aligned chunks for retrieval."""
from __future__ import annotations


def chunk_text(text: str, size: int = 600, overlap: int = 120) -> list[str]:
    """Return a list of chunks of at most ``size`` characters.

    Chunk boundaries snap to whitespace so words aren't split, and consecutive
    chunks overlap by roughly ``overlap`` characters so an answer isn't lost at a
    boundary.
    """
    if size <= 0:
        raise ValueError("size must be positive")
    if overlap < 0 or overlap >= size:
        raise ValueError("overlap must be >= 0 and < size")

    text = text.strip()
    if not text:
        return []

    chunks: list[str] = []
    start = 0
    n = len(text)

    while start < n:
        end = min(start + size, n)
        # Snap the end back to the last whitespace so we don't split a word,
        # unless we're already at the end of the text.
        if end < n:
            ws = text.rfind(" ", start, end)
            if ws != -1 and ws > start:
                end = ws
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= n:
            break
        # Step forward, keeping `overlap` chars of context; always advance.
        start = max(end - overlap, start + 1)

    return chunks
