"""Central configuration. Everything tunable lives here."""
from pathlib import Path
import os

PROJECT_ROOT = Path(__file__).resolve().parent

# Where your source documents live. This repo ships with NO documents — add your
# own Markdown/text files here (subfolders are walked recursively).
DOCS_DIR = Path(os.getenv("RAG_DOCS_DIR", str(PROJECT_ROOT / "documents")))

# Artifacts (git-ignored, safe to delete; recreated by `ingest.py --rebuild`).
DB_PATH = PROJECT_ROOT / "index.db"
CHROMA_DIR = PROJECT_ROOT / "chroma_data"
MANIFEST_PATH = PROJECT_ROOT / ".ingest_manifest.json"

# Backend: "fts" = SQLite FTS5 keyword search (stdlib only, default).
#          "chroma" = Chroma vector database (semantic search; pip install chromadb).
BACKEND = os.getenv("RAG_BACKEND", "fts")

# Chunking and retrieval.
CHUNK_SIZE = 600
CHUNK_OVERLAP = 120
DEFAULT_TOP_K = 5

TEXT_EXTS = {".md", ".markdown", ".txt"}
