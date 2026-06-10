import os
from fastapi import APIRouter, BackgroundTasks, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from uuid import uuid4
from app.workers.ingest_worker import ingest_document
from app.core.logging import logger
from app.services.metadata_store import save_job_status

router = APIRouter()


class IngestRequest(BaseModel):
    file_path: str


@router.post("/ingest")
async def ingest_endpoint(req: IngestRequest, background_tasks: BackgroundTasks):
    if not os.path.exists(req.file_path):
        logger.error("File not found: %s", req.file_path)
        raise HTTPException(status_code=400, detail={"error": "file_not_found"})

    if not req.file_path.lower().endswith(".pdf"):
        logger.error("Invalid file type: %s", req.file_path)
        raise HTTPException(status_code=400, detail={"error": "invalid_file_type"})

    job_id = str(uuid4())
    # persist queued status for external polling
    try:
        save_job_status(job_id, "queued")
    except Exception:
        logger.exception("Failed to persist job status for %s", job_id)
    background_tasks.add_task(ingest_document, job_id, req.file_path)
    logger.info("Enqueued ingest job %s for %s", job_id, req.file_path)
    return JSONResponse({"job_id": job_id})
