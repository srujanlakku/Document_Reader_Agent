import openai
import asyncio
from app.core.config import settings
from app.services.vector_store import search_index
from app.services.metadata_store import load_metadata
from app.core.logging import logger
from tenacity import retry, wait_exponential, stop_after_attempt
import numpy as np

SYSTEM_PROMPT = (
    "You are a document QA assistant. Use only the supplied context. "
    "Never use external knowledge. Never infer. Never speculate. "
    "If the answer is not found in the context, respond exactly: \"The answer is not present in the document.\""
    " Do NOT add any additional text or commentary beyond the exact sentence."
)


class QAService:
    def __init__(self):
        if settings.openai_api_key:
            openai.api_key = settings.openai_api_key
        else:
            logger.warning("OPENAI_API_KEY not set; LLM calls may be mocked in tests or will fail at runtime.")

    async def answer(self, job_id: str, question: str):
        meta = load_metadata(job_id)
        chunks = meta.get("chunks", [])
        if not chunks:
            raise ValueError("empty_document")

        from app.services.embeddings import embed_texts

        qv = embed_texts([question]).astype(np.float32)
        distances, indices = search_index(job_id, qv, top_k=settings.retrieval_top_k)
        scores = distances[0].tolist()
        positions = indices[0].tolist()

        # Use the best retrieved score to decide availability
        best_score = max(scores) if scores else 0.0
        if not scores or best_score < settings.retrieval_threshold:
            logger.info("Low retrieval score for job %s: %s (best=%s)", job_id, scores, best_score)
            return "The answer is not present in the document.", []

        selected = []
        sources = []
        for score, pos in zip(scores, positions):
            if pos < 0:
                continue
            chunk = chunks[pos]
            selected.append(f"Page {chunk['page_number']}: {chunk['chunk_text']}")
            excerpt = (chunk.get("chunk_text") or "")[:200]
            sources.append({
                "page": chunk["page_number"],
                "chunk_id": chunk["chunk_id"],
                "excerpt": excerpt,
                "score": float(score),
            })

        context = "\n---\n".join(selected)
        prompt = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ]

        answer = await self._call_llm(prompt)
        return answer, sources

    @retry(wait=wait_exponential(min=1, max=10), stop=stop_after_attempt(3))
    async def _call_llm(self, messages):
        try:
            return await asyncio.to_thread(self._sync_chat, messages)
        except Exception as exc:
            logger.exception("LLM call failed: %s", exc)
            raise

    def _sync_chat(self, messages):
        response = openai.ChatCompletion.create(model="gpt-4o-mini", messages=messages, max_tokens=512)
        choices = response.get("choices", [])
        if not choices:
            raise RuntimeError("empty_response")
        return choices[0]["message"]["content"].strip()
