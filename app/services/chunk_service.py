def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 150) -> list[str]:
    if not text:
        return []

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = min(start + chunk_size, text_length)
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        start = end - overlap

    return chunks


def chunk_pages(pages: list[dict], chunk_size: int = 1000, overlap: int = 150) -> list[dict]:
    items = []
    chunk_index = 0

    for page in pages:
        page_number = page["page"]
        page_chunks = chunk_text(page["text"], chunk_size=chunk_size, overlap=overlap)

        for content in page_chunks:
            items.append({
                "chunk_index": chunk_index,
                "page": page_number,
                "content": content,
            })
            chunk_index += 1

    return items