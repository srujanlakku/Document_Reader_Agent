import os
import faiss
from app.core.config import settings
from app.core.logging import logger


def ensure_dirs():
    os.makedirs(settings.vectorstore_path, exist_ok=True)


def index_path(job_id: str):
    ensure_dirs()
    return os.path.join(settings.vectorstore_path, f"{job_id}.index")


def build_faiss_index(job_id: str, vectors):
    d = vectors.shape[1]
    index = faiss.IndexFlatIP(d)
    index.add(vectors)
    path = index_path(job_id)
    faiss.write_index(index, path)
    logger.info("Saved FAISS index for %s to %s", job_id, path)
    return path


def load_faiss_index(job_id: str):
    path = index_path(job_id)
    if not os.path.exists(path):
        raise FileNotFoundError("Index not found")
    return faiss.read_index(path)


def search_index(job_id: str, query_vector, top_k: int = 5):
    index = load_faiss_index(job_id)
    distances, indices = index.search(query_vector, top_k)
    return distances, indices
