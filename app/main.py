from fastapi import FastAPI
from app.api import ingest, ask, jobs
from app.core.logging import setup_logging

app = FastAPI(title="Document Q&A Service")
setup_logging()

app.include_router(ingest.router, tags=["ingest"])
app.include_router(ask.router, tags=["ask"])
app.include_router(jobs.router, tags=["jobs"])

@app.get("/health")
async def health():
    return {"status": "ok"}
