"""Compare whole-document retrieval with the chunk_search example."""

from rag import add_embeddings, cosine_similarity, get_embedding, load_documents
from settings import load_settings


def search(query, documents, top_k=3):
    vector = get_embedding(query)
    results = [
        {
            "score": cosine_similarity(vector, doc["vector"]),
            "source": doc["source"],
            "size": len(doc["text"]),
        }
        for doc in documents
    ]
    return sorted(results, key=lambda rec: rec["score"], reverse=True)[:top_k]


def main():
    load_settings()
    documents = add_embeddings(load_documents())
    query = "How do I request annual leave?"
    print(query)
    for result in search(query, documents):
        print(f"{result['score']:.2f}  {result['source']} ({result['size']} characters)")


if __name__ == "__main__":
    main()
