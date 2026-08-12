"""Index documents from DOCS_DIR. Supports incremental updates.

Usage:
    python ingest.py            # index new/changed files only
    python ingest.py --rebuild  # wipe and re-index everything
"""
from __future__ import annotations

import argparse
import hashlib
import json

import config
from chunker import chunk_text
from store import get_store


def _file_hash(p) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _load_manifest() -> dict:
    if config.MANIFEST_PATH.exists():
        return json.loads(config.MANIFEST_PATH.read_text(encoding="utf-8"))
    return {}


def _save_manifest(m: dict) -> None:
    config.MANIFEST_PATH.write_text(json.dumps(m, indent=2), encoding="utf-8")


def _iter_docs():
    for p in sorted(config.DOCS_DIR.rglob("*")):
        if p.is_file() and p.suffix.lower() in config.TEXT_EXTS:
            yield p


def main() -> None:
    ap = argparse.ArgumentParser(description="Index documents for search.")
    ap.add_argument("--rebuild", action="store_true", help="wipe and re-index all")
    args = ap.parse_args()

    config.DOCS_DIR.mkdir(parents=True, exist_ok=True)
    store = get_store()
    manifest = {} if args.rebuild else _load_manifest()
    if args.rebuild:
        store.clear()

    seen: set[str] = set()
    changed = 0
    for p in _iter_docs():
        rel = str(p.relative_to(config.DOCS_DIR)).replace("\\", "/")
        seen.add(rel)
        h = _file_hash(p)
        if not args.rebuild and manifest.get(rel) == h:
            continue
        store.delete_path(rel)
        chunks = chunk_text(
            p.read_text(encoding="utf-8", errors="replace"),
            config.CHUNK_SIZE,
            config.CHUNK_OVERLAP,
        )
        store.add(rel, chunks)
        manifest[rel] = h
        changed += 1
        print(f"indexed {rel} ({len(chunks)} chunks)")

    # Drop files that no longer exist on disk.
    for rel in list(manifest):
        if rel not in seen:
            store.delete_path(rel)
            del manifest[rel]
            print(f"removed {rel}")

    _save_manifest(manifest)
    store.close()
    print(f"done — {changed} file(s) updated, {len(manifest)} indexed.")


if __name__ == "__main__":
    main()
