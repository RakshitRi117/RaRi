"""Store sample embeddings in a separate persistent Chroma collection."""

from rag import SAMPLES, create_chunks, get_embedding
from settings import ROOT, load_settings


def main():
    import chromadb

    load_settings()
    chunks = create_chunks(SAMPLES)
    documents = [c["text"] for c in chunks]
    chroma = chromadb.PersistentClient(path=str(ROOT / ".rari" / "chroma"))
    collection = chroma.get_or_create_collection(
        name="rari_demo_index", configuration={"hnsw": {"space": "cosine"}}
    )
    collection.upsert(
        ids=[f"{c['source']}:{c['chunk_id']}" for c in chunks],
        documents=documents,
        embeddings=[get_embedding(text) for text in documents],
    )
    query = "When does the studio ship preview builds?"
    results = collection.query(query_embeddings=[get_embedding(query)], n_results=1)
    print(results["documents"][0])


if __name__ == "__main__":
    main()
