import os
import json
from app.core.config import settings
from datetime import datetime, timezone


def ensure_dirs():
    os.makedirs(settings.metadata_path, exist_ok=True)


def metadata_path(job_id: str):
    ensure_dirs()
    return os.path.join(settings.metadata_path, f"{job_id}.json")


def job_status_path(job_id: str):
    ensure_dirs()
    return os.path.join(settings.metadata_path, f"{job_id}.job.json")


def save_metadata(job_id: str, chunks):
    path = metadata_path(job_id)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump({"job_id": job_id, "chunks": chunks}, handle, ensure_ascii=False, indent=2)
    return path


def load_metadata(job_id: str):
    path = metadata_path(job_id)
    if not os.path.exists(path):
        raise FileNotFoundError("Metadata not found")
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def save_job_status(job_id: str, status: str, error: str | None = None):
    path = job_status_path(job_id)
    payload = {
        "job_id": job_id,
        "status": status,
        "error": error,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
    return path


def load_job_status(job_id: str):
    path = job_status_path(job_id)
    if not os.path.exists(path):
        raise FileNotFoundError("Job status not found")
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)
