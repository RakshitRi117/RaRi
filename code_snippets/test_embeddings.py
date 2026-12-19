"""Embed a batch of short strings in one request."""

from settings import get_client, load_settings, required


def main():
    load_settings()
    response = get_client().embeddings.create(
        model=required("EMBED_MODEL"),
        input=["I write Python", "Python is a language", "He is a good coder"],
    )
    for i, item in enumerate(response.data):
        print(f"Embedding {i} has {len(item.embedding)} values")
        print(item.embedding[:5])


if __name__ == "__main__":
    main()
