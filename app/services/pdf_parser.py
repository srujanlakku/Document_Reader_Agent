import fitz
from app.core.logging import logger


def extract_pages(file_path: str):
    try:
        doc = fitz.open(file_path)
    except Exception as exc:
        logger.error("Failed to open PDF %s: %s", file_path, exc)
        raise

    pages = []
    for i in range(doc.page_count):
        page = doc.load_page(i)
        text = page.get_text().strip()
        pages.append({"page_number": i + 1, "text": text})
    return pages
