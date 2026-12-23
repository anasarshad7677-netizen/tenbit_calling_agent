from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import List

import chromadb
from chromadb.utils import embedding_functions

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = BASE_DIR / "config" / "client_config.json"
KB_ROOT = BASE_DIR / "knowledge_base"
DB_DIR = BASE_DIR / "chroma_db"


def load_client_config() -> dict:
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def resolve_kb_dir(client_id: str) -> Path:
    client_dir = KB_ROOT / client_id
    if client_dir.exists() and any(client_dir.glob("*.md")):
        return client_dir
    return KB_ROOT


def get_collection(client_id: str):
    embed_model = os.getenv("EMBED_MODEL", "all-MiniLM-L6-v2")
    client = chromadb.PersistentClient(path=str(DB_DIR))
    embed_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name=embed_model
    )
    return client.get_or_create_collection(
        name=f"kb_{client_id}",
        embedding_function=embed_fn,
    )


def chunk_markdown(text: str, chunk_size: int = 380, overlap: int = 60) -> List[str]:
    sections = [s.strip() for s in text.split("\n#") if s.strip()]
    chunks: List[str] = []
    for i, section in enumerate(sections):
        if i > 0:
            section = "#" + section
        cleaned = " ".join(section.split())
        if not cleaned:
            continue
        start = 0
        while start < len(cleaned):
            end = start + chunk_size
            chunks.append(cleaned[start:end])
            if end >= len(cleaned):
                break
            start = max(0, end - overlap)
    return chunks

def delete_file_chunks(collection, source_name: str) -> None:
    collection.delete(where={"source": source_name})


def upsert_markdown_file(collection, file_path: Path) -> int:
    source_name = file_path.name
    content = file_path.read_text(encoding="utf-8")
    chunks = chunk_markdown(content)

    # Remove stale chunks first so updates/deletions stay exact
    delete_file_chunks(collection, source_name)
    if not chunks:
        return 0

    file_hash = hashlib.md5(content.encode("utf-8")).hexdigest()[:8]
    ids = [f"{source_name}:{file_hash}:{i}" for i in range(len(chunks))]
    metadatas = [{"source": source_name, "chunk_index": i} for i in range(len(chunks))]

    collection.add(ids=ids, documents=chunks, metadatas=metadatas)
    return len(chunks)


def sync_knowledge_base(client_id: str | None = None) -> dict:
    cfg = load_client_config()
    cid = client_id or cfg.get("client_id", "tenbitflow")
    kb_dir = resolve_kb_dir(cid)
    collection = get_collection(cid)

    disk_files = {p.name: p for p in kb_dir.glob("*.md")}

    # Delete chunks for .md files that were removed from disk
    existing = collection.get(include=["metadatas"])
    existing_sources = {
        m.get("source")
        for m in (existing.get("metadatas") or [])
        if m and m.get("source")
    }
    deleted_sources = sorted(src for src in existing_sources if src not in disk_files)
    for src in deleted_sources:
        delete_file_chunks(collection, src)

    # Add or update current .md files
    synced_files = {}
    for name, path in sorted(disk_files.items()):
        synced_files[name] = upsert_markdown_file(collection, path)

    return {
        "client_id": cid,
        "kb_dir": str(kb_dir),
        "deleted_sources": deleted_sources,
        "synced_files": synced_files,
        "total_chunks": sum(synced_files.values()),
    }


def delete_markdown_file(filename: str, client_id: str | None = None) -> dict:
    cfg = load_client_config()
    cid = client_id or cfg.get("client_id", "tenbitflow")
    kb_dir = resolve_kb_dir(cid)
    target = kb_dir / filename

    if target.exists():
        target.unlink()

    collection = get_collection(cid)
    delete_file_chunks(collection, filename)
    return {"deleted": filename, "client_id": cid}


if __name__ == "__main__":
    result = sync_knowledge_base()
    print(json.dumps(result, indent=2))