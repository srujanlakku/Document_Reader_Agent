from typing import List, Dict
from pydantic import BaseModel


class IngestResponse(BaseModel):
    job_id: str


class QAResponse(BaseModel):
    answer: str
    sources: List[Dict]
