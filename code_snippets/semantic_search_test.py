"""Compare two related sentences with an unrelated one."""

from rag import cosine_similarity, get_embedding
from settings import load_settings


def main():
    load_settings()
    texts = [
        "Python is a programming language",
        "Python is used to write AI code snippets",
        "I love eating apples every morning",
    ]
    first, second, third = map(get_embedding, texts)
    print(f"Texts 1 and 2   {cosine_similarity(first, second):.2f}")
    print(f"Texts 1 and 3   {cosine_similarity(first, third):.2f}")


if __name__ == "__main__":
    main()
