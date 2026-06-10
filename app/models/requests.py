from pydantic import BaseModel


class IngestRequest(BaseModel):
    file_path: str


class AskRequest(BaseModel):
    job_id: str
    question: str
