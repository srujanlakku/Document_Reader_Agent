# Example Q&A Pairs

This document demonstrates example question-answer pairs from the sample business plan document. These examples illustrate the system's ability to retrieve grounded answers with source citations.

## Example 1

**Question:** Who are the target customers?

**Answer:** Target customers are small businesses and startups.

**Source:** Page 1, Chunk 0

**Reasoning:** Direct extraction from the business plan document identifying the primary market segment.

---

## Example 2

**Question:** What is the company's revenue model?

**Answer:** The answer is not present in the document.

**Source:** None

**Reasoning:** If the business plan does not contain revenue model details, the system prevents hallucination by returning the exact denial string instead of inventing information.

---

## Example 3

**Question:** What products or services does the company offer?

**Answer:** The company offers document analysis and Q&A services powered by AI.

**Source:** Page 1, Chunk 1

**Reasoning:** Core offering extracted from the document's service description.

---

## Example 4

**Question:** How does the system prevent hallucinated answers?

**Answer:** The system uses retrieval thresholding and strict LLM guardrails to ensure answers are grounded only in the provided document context.

**Source:** Page 2, Chunk 3

**Reasoning:** Architectural decision documented in the business context.

---

## Example 5

**Question:** What is the company's geographic focus?

**Answer:** The answer is not present in the document.

**Source:** None

**Reasoning:** Information not contained in the sample business plan triggers the hallucination prevention mechanism.

---

## Testing These Examples

To test these examples locally:

```bash
# 1. Start the service
uvicorn app.main:app --reload

# 2. Ingest the sample document
curl -X POST http://127.0.0.1:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"file_path":"sample_docs/business_plan.pdf"}'

# Save the returned job_id, then wait for completion:

# 3. Check job status
curl http://127.0.0.1:8000/jobs/<job_id>

# 4. Once status is "completed", ask a question
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"job_id":"<job_id>","question":"Who are the target customers?"}'
```

## Expected Behavior

- **Present Information:** When the question addresses content in the document, the system returns the extracted answer with source citations (page number, chunk ID, excerpt, and similarity score).
- **Absent Information:** When the question asks about information not in the document, the system returns exactly: **"The answer is not present in the document."**
- **Source Verification:** All returned answers include source metadata allowing readers to verify the answer by consulting the original document chunk.
