from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from app.services.qa_service import QAService
from app.core.logging import logger

router = APIRouter()


class AskRequest(BaseModel):
    job_id: str
    question: str


@router.post("/ask")
async def ask_endpoint(req: AskRequest):
    if not req.question or not req.question.strip():
        raise HTTPException(status_code=400, detail={"error": "empty_question"})

    try:
        service = QAService()
        answer, sources = await service.answer(req.job_id, req.question)
        return JSONResponse({"answer": answer, "sources": sources})
    except FileNotFoundError:
        logger.error("Invalid job id: %s", req.job_id)
        raise HTTPException(status_code=404, detail={"error": "invalid_job_id"})
    except ValueError as exc:
        logger.error("Ask validation failed: %s", exc)
        raise HTTPException(status_code=400, detail={"error": str(exc)})
    except Exception as exc:
        logger.exception("Ask failed: %s", exc)
        raise HTTPException(status_code=500, detail={"error": "ask_failed", "message": str(exc)})
