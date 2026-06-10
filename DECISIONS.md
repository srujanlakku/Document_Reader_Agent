# DECISIONS

## Why FastAPI
FastAPI provides async-first endpoints, automatic OpenAPI docs, and strong request validation through Pydantic. It is lightweight and production-ready for REST API services.

## Why FAISS
FAISS offers efficient, disk-persisted vector similarity search that is easy to integrate and performs well for document retrieval.

## Why Sentence Transformers
`all-MiniLM-L6-v2` is a compact and fast semantic embedding model compatible with the OpenAI-style retrieval use case.

## Why BackgroundTasks
FastAPI `BackgroundTasks` enables ingestion to start immediately without blocking the request lifecycle.

## Why chunk overlap
A 150-character overlap preserves context across chunk boundaries and reduces the chance of losing answers at page segment edges.

## Why retrieval threshold
A similarity threshold prevents weak matches from being passed to the LLM, reducing hallucination risk.

## Why GPT-4o-mini
GPT-4o-mini offers a modern instruction-following interface while being more cost-effective than larger models.

## Tradeoffs
- Uses local FAISS persistence instead of managed vector databases for simplicity.
- Background task ingestion is suitable for single-instance deployment but can be upgraded to worker queues for scale.

## Scalability considerations
- Larger document volumes should shard indexes or move to a vector DB.
- In production, use async-safe LLM integration or threadpool execution for OpenAI calls.

## Future Improvements

- Secure upload flow
- Authentication
- Durable background queue
- Vector store caching
- Managed vector database
- Token-aware chunking
- Re-ranking
- Monitoring and observability
