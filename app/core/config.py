from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    app_name: str = "Al Noor Medical Group — HR Policy Copilot"
    app_env: str = "development"
    openai_api_key: str = ""
    tavily_api_key: str = ""
    qdrant_url: str = ""
    qdrant_api_key: str = ""
    qdrant_collection: str = "fde-hr-policy-rag"
    qdrant_namespace: str = ""
    qdrant_local_path: str = ""
    auto_seed: bool = True
    rate_limit_per_hour: int = 40
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_backend: str = "hf"  # "hf" (torch) or "fastembed" (ONNX, low RAM)
    fastembed_cache_dir: str = ""
    embedding_threads: int | None = None
    openai_model: str = "gpt-4o-mini"
    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-20b"
    top_k: int = 4
    max_retries: int = 1
    security_enabled: bool = True
    security_block_injection: bool = True
    security_redact_pii: bool = True
    security_redact_before_llm: bool = True
    security_max_input_chars: int = 3000
    admin_api_key: str = "change-me-in-production"
    audit_db_path: str = str(BASE_DIR / "data" / "audit.db")
    upload_dir: str = str(BASE_DIR / "uploads")
    sample_kb_dir: str = str(BASE_DIR / "data" / "sample_kb")
    model_config = SettingsConfigDict(env_file=str(BASE_DIR / ".env"), extra="ignore")




@lru_cache
def get_settings() -> Settings:
    return Settings()