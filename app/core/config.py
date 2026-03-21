"""
Core Configuration Module
Handles environment variables and application settings
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """Application configuration settings"""

    # Ignore non-modeled env vars (e.g., POSTGRES_* helpers) so startup is resilient.
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )
    
    # Application
    app_name: str = Field(default="Personalized Medical AI", alias="APP_NAME")
    app_version: str = Field(default="1.0.0", alias="APP_VERSION")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    debug: bool = Field(default=True, alias="DEBUG")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    
    # Server
    host: str = Field(default="0.0.0.0", alias="HOST")
    port: int = Field(default=8000, alias="PORT")
    workers: int = Field(default=4, alias="WORKERS")
    
    # Database
    database_url: str = Field(
        default="postgresql+asyncpg://medai:medai_password@localhost:5432/medical_ai",
        alias="DATABASE_URL"
    )
    
    # Ollama
    ollama_base_url: str = Field(default="http://localhost:11434", alias="OLLAMA_BASE_URL")
    ollama_model: str = Field(default="tinyllama", alias="OLLAMA_MODEL")
    ollama_timeout: int = Field(default=60, alias="OLLAMA_TIMEOUT")
    
    # Gemini
    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")
    gemini_model: str = Field(default="gemini-1.5-pro", alias="GEMINI_MODEL")
    gemini_timeout: int = Field(default=90, alias="GEMINI_TIMEOUT")
    
    # Hybrid LLM
    llm_complexity_threshold: int = Field(default=70, alias="LLM_COMPLEXITY_THRESHOLD")
    use_hybrid_llm: bool = Field(default=True, alias="USE_HYBRID_LLM")
    fallback_to_gemini: bool = Field(default=True, alias="FALLBACK_TO_GEMINI")
    
    # Embeddings
    embedding_model: str = Field(default="all-MiniLM-L6-v2", alias="EMBEDDING_MODEL")
    embedding_dim: int = Field(default=384, alias="EMBEDDING_DIM")
    batch_size: int = Field(default=32, alias="BATCH_SIZE")
    
    # Vector Store
    vector_store_type: str = Field(default="faiss", alias="VECTOR_STORE_TYPE")
    vector_index_path: str = Field(default="./data/faiss_index", alias="VECTOR_INDEX_PATH")
    medical_corpus_path: str = Field(default="./data/medical_corpus.json", alias="MEDICAL_CORPUS_PATH")
    top_k_retrieval: int = Field(default=10, alias="TOP_K_RETRIEVAL")
    rerank_top_k: int = Field(default=5, alias="RERANK_TOP_K")
    
    # RAG
    query_expansion: bool = Field(default=True, alias="QUERY_EXPANSION")
    semantic_search: bool = Field(default=True, alias="SEMANTIC_SEARCH")
    context_window: int = Field(default=4000, alias="CONTEXT_WINDOW")
    max_context_chunks: int = Field(default=5, alias="MAX_CONTEXT_CHUNKS")
    
    # Verification
    enable_verification: bool = Field(default=True, alias="ENABLE_VERIFICATION")
    verification_steps: int = Field(default=6, alias="VERIFICATION_STEPS")
    min_citation_confidence: float = Field(default=0.8, alias="MIN_CITATION_CONFIDENCE")
    citation_required: bool = Field(default=True, alias="CITATION_REQUIRED")
    
    # Safety & Performance
    max_retries: int = Field(default=3, alias="MAX_RETRIES")
    retry_delay: int = Field(default=2, alias="RETRY_DELAY")
    request_timeout: int = Field(default=180, alias="REQUEST_TIMEOUT")
    max_concurrent_requests: int = Field(default=50, alias="MAX_CONCURRENT_REQUESTS")
    
    # Logging
    log_file: str = Field(default="./logs/app.log", alias="LOG_FILE")
    log_rotation: str = Field(default="500 MB", alias="LOG_ROTATION")
    log_retention: str = Field(default="30 days", alias="LOG_RETENTION")
    
@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Global settings instance
settings = get_settings()
