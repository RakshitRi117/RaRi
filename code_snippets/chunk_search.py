"""Compare the closest paragraphs in the cached knowledge base."""

from rag import load_chunks, search
from settings import load_settings


def main():
    load_settings()
    chunks = load_chunks()
    print(f"Indexed {len(chunks)} passages")
    query = "How do I request annual leave?"
    print(query)
    for result in search(query, top_k=3):
        print(f"{result['score']:.2f}  {result['source']} #{result['chunk_id']}")
        print(result["text"])


if __name__ == "__main__":
    main()
