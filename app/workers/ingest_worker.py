import numpy as np
from app.services.pdf_parser import extract_pages
from app.services.chunker import chunk_pages
from app.services.vector_store import build_faiss_index
from app.services.metadata_store import save_metadata
from app.core.logging import logger
from app.services.metadata_store import save_job_status


def ingest_document(job_id: str, file_path: str):
    logger.info("Starting ingestion %s for %s", job_id, file_path)
    try:
        # mark processing
        try:
            save_job_status(job_id, "processing")
        except Exception:
            logger.exception("Failed to persist processing status for %s", job_id)
        pages = extract_pages(file_path)
        if not pages:
            raise ValueError("empty_pdf")

        chunks = chunk_pages(pages)
        if not chunks:
            raise ValueError("empty_document")

        from app.services.embeddings import embed_texts

        texts = [chunk["chunk_text"] for chunk in chunks]
        vectors = embed_texts(texts).astype(np.float32)
        build_faiss_index(job_id, vectors)
        save_metadata(job_id, chunks)
        try:
            save_job_status(job_id, "completed")
        except Exception:
            logger.exception("Failed to persist completed status for %s", job_id)
        logger.info("Ingestion succeeded for %s", job_id)
    except Exception as exc:
        logger.exception("Ingestion failed for %s: %s", job_id, exc)
        try:
            save_job_status(job_id, "failed", error=str(exc))
        except Exception:
            logger.exception("Failed to persist failed status for %s", job_id)
        raise
