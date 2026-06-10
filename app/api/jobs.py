from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from app.services.metadata_store import load_job_status
from app.core.logging import logger

router = APIRouter()


@router.get("/jobs/{job_id}")
async def get_job_status(job_id: str):
    try:
        status = load_job_status(job_id)
        return JSONResponse(status)
    except FileNotFoundError:
        logger.error("Job status not found: %s", job_id)
        raise HTTPException(status_code=404, detail={"error": "job_not_found"})
    except Exception as exc:
        logger.exception("Failed to load job status %s: %s", job_id, exc)
        raise HTTPException(status_code=500, detail={"error": "job_status_failed"})
