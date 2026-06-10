from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openai_api_key: str | None = None
    vectorstore_path: str = "./data/vectorstores"
    metadata_path: str = "./data/metadata"
    sentence_transformer_model: str = "all-MiniLM-L6-v2"
    embedding_dim: int = 384
    retrieval_top_k: int = 5
    retrieval_threshold: float = 0.2
    log_level: str = "INFO"

    class Config:
        env_file = ".env"


settings = Settings()
