# utils.py

def split_text(text, max_length=1000):
    words = text.split()
    chunks = []
    current = []

    for word in words:
        current.append(word)

        if len(current) >= max_length:
            chunks.append(" ".join(current))
            current = []

    if current:
        chunks.append(" ".join(current))

    return chunks