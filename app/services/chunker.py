from typing import List, Dict


def chunk_pages(pages: List[Dict], chunk_size: int = 900, overlap: int = 150):
    chunks = []
    chunk_id = 0
    for page in pages:
        text = page.get("text", "") or ""
        start = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append({
                    "chunk_id": chunk_id,
                    "page_number": page.get("page_number"),
                    "chunk_text": chunk_text,
                })
                chunk_id += 1
            if end == len(text):
                break
            start = max(0, end - overlap)
    return chunks
