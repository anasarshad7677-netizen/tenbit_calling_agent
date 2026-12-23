from __future__ import annotations

import json
import re
from typing import List

from rag.ingest import get_collection, load_client_config

MAX_CHUNK_CHARS = 450


def strip_markdown_for_voice(text: str) -> str:
    # Remove fenced code blocks and inline code
    text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    # Convert markdown links [label](url) -> label
    text = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)
    # Remove stray URLs, headings, and markdown emphasis/list markers without mangling hyphens
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*[-*+]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"[*_~`]+", "", text)
    return " ".join(text.split())


def retrieve_context(
    query: str,
    top_k: int = 4,
    client_id: str | None = None,
) -> List[dict]:
    if top_k <= 0 or not query.strip():
        return []

    try:
        cfg = load_client_config()
        cid = client_id or cfg.get("client_id", "tenbitflow")
        collection = get_collection(cid)

        count = collection.count()
        if count == 0:
            return []

        results = collection.query(
            query_texts=[query],
            n_results=min(top_k, count),
            include=["documents", "metadatas", "distances"],
        )
    except Exception:
        return []

    docs = (results.get("documents") or [[]])[0]
    metas = (results.get("metadatas") or [[]])[0]
    dists = (results.get("distances") or [[]])[0]

    items: List[dict] = []
    for doc, meta, dist in zip(docs, metas, dists):
        cleaned = strip_markdown_for_voice(doc or "")
        if len(cleaned) > MAX_CHUNK_CHARS:
            cleaned = cleaned[:MAX_CHUNK_CHARS].rsplit(" ", 1)[0] + "..."
        items.append(
            {
                "source": (meta or {}).get("source", "unknown"),
                "distance": round(float(dist), 4) if dist is not None else None,
                "text": cleaned,
            }
        )
    return items


def format_voice_context(query: str, top_k: int = 4) -> str:
    items = retrieve_context(query=query, top_k=top_k)
    if not items:
        return ""
    return "\n".join(f"[{item['source']}] {item['text']}" for item in items)


if __name__ == "__main__":
    sample_query = "What does Productive Timer do?"
    hits = retrieve_context(sample_query, top_k=3)
    print(json.dumps(hits, indent=2))
