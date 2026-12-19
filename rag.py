"""Split text into paragraphs, cache embeddings and rank with cosine similarity."""

import hashlib
import json
import os
import re
from collections import Counter
from pathlib import Path

from memory import write_json
from settings import ROOT, get_client, path_for, required

SAMPLES = ROOT / "examples" / "knowledge_base"


def get_embedding(text):
    response = get_client().embeddings.create(model=required("EMBED_MODEL"), input=text)
    return response.data[0].embedding


def cosine_similarity(a, b):
    import numpy as np

    norm = np.linalg.norm(a) * np.linalg.norm(b)
    return float(np.dot(a, b) / norm) if norm else 0.0


def load_documents(folder=None):
    directory = Path(folder) if folder is not None else path_for("KB_FOLDER", SAMPLES)
    if not directory.is_dir():
        raise FileNotFoundError("KB_FOLDER does not point to a directory.")
    return [
        {"source": path.name, "text": path.read_text(encoding="utf-8-sig")}
        for path in sorted(directory.glob("*.txt"))
        if path.is_file() and not path.is_symlink()
    ]


def chunk_document(document):
    sections = re.split(r"\n[ \t]*\n+", document["text"])
    parts = (s.strip() for s in sections if s.strip())
    return [
        {"source": document["source"], "chunk_id": i, "text": part}
        for i, part in enumerate(parts)
    ]


def create_chunks(folder=None):
    return [c for d in load_documents(folder) for c in chunk_document(d)]


def add_embeddings(chunks):
    for chunk in chunks:
        chunk["vector"] = get_embedding(chunk["text"])
    return chunks


def load_chunks():
    """Build only on demand. Refresh when source, provider or model changes."""
    chunks = create_chunks()
    if not chunks:
        return []
    path = path_for("VECTOR_STORE_FILE", ".rari/vectors.json")
    identity = [required("EMBED_MODEL"), os.getenv("BASE_URL", ""), chunks]
    key = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    try:
        stored = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(stored, dict) and stored.get("fingerprint") == key:
            vectors = stored.get("vectors")
            if isinstance(vectors, list) and len(vectors) == len(chunks) and all(
                isinstance(v, list) and v and all(isinstance(x, (int, float)) for x in v)
                for v in vectors
            ):
                return [dict(c, vector=v) for c, v in zip(chunks, vectors)]
    except (FileNotFoundError, ValueError):
        pass
    add_embeddings(chunks)
    write_json(path, {"fingerprint": key, "vectors": [c["vector"] for c in chunks]})
    return chunks


def rank(chunks, score, top_k):
    results = [
        {
            "score": float(score(c)),
            "source": c["source"],
            "chunk_id": c["chunk_id"],
            "text": c["text"],
            "size": len(c["text"]),
        }
        for c in chunks
    ]
    return sorted(results, key=lambda r: r["score"], reverse=True)[:max(0, top_k)]


def search(query, top_k=3):
    chunks = load_chunks()
    if not chunks:
        return []
    vector = get_embedding(query)
    return rank(chunks, lambda c: cosine_similarity(vector, c["vector"]), top_k)


def sample_search(query, top_k=2):
    """Offline demo. Rank the bundled paragraphs by overlapping words."""
    stop = set("the is are am and when can we our how do i what to on for a in of my".split())

    def tokens(text):
        return Counter(w.rstrip("s") for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in stop)

    terms = tokens(query)

    def overlap(chunk):
        words = tokens(chunk["text"])
        return sum((terms & words).values()) / max(1, len(terms))

    return [r for r in rank(create_chunks(SAMPLES), overlap, top_k) if r["score"] > 0]
