"""Stream text one delta at a time and reconstruct the response."""

from settings import get_client, load_settings, required


def main():
    load_settings()
    stream = get_client().chat.completions.create(
        model=required("MODEL"),
        messages=[{"role": "user", "content": "Explain an API in under 100 words."}],
        stream=True,
    )
    parts = []
    for chunk in stream:
        if not chunk.choices:
            continue
        piece = chunk.choices[0].delta.content
        if piece:
            print(piece, end="", flush=True)
            parts.append(piece)
    print("\nFull response")
    print("".join(parts))


if __name__ == "__main__":
    main()
