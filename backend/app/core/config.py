import os
from pathlib import Path
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator

# The backend directory (where this file lives: backend/app/core/)
# Go up 3 levels: core -> app -> backend -> project root
_BACKEND_DIR = Path(__file__).resolve().parent.parent.parent   # .../NetSphere/backend
_PROJECT_ROOT = _BACKEND_DIR.parent                             # .../NetSphere

# Load .env from project root so paths are consistent regardless of CWD
_ENV_FILE = str(_PROJECT_ROOT / ".env")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=_ENV_FILE,
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="allow"
    )

    PROJECT_NAME: str = "NetSentinel AI"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Application Mode: demo | offline | live
    NETSENTINEL_MODE: str = "demo"
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = "netsentinel-insecure-secret-key-32chars"
    
    # Database (resolved relative to backend dir so the DB file lands in backend/)
    DATABASE_URL: str = f"sqlite:///{_BACKEND_DIR}/netsentinel.db"
    
    # LLM Settings
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-2.5-flash"
    
    # RAG & Embeddings (default: project-root-relative)
    CHROMA_PERSIST_DIRECTORY: str = str(_PROJECT_ROOT / "knowledge_base_chroma")
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # ML Models (default: project-root-relative)
    ML_MODEL_PATH: str = str(_PROJECT_ROOT / "ml" / "artifacts" / "rf_model.joblib")
    ML_METADATA_PATH: str = str(_PROJECT_ROOT / "ml" / "artifacts" / "model_metadata.json")
    
    # Sensors (default: project-root-relative)
    SURICATA_EVE_PATH: str = str(_PROJECT_ROOT / "sensor" / "suricata" / "eve.json")
    ZEEK_CONN_PATH: str = str(_PROJECT_ROOT / "sensor" / "zeek" / "conn.log")
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000"]

    @field_validator(
        "CHROMA_PERSIST_DIRECTORY",
        "ML_MODEL_PATH",
        "ML_METADATA_PATH",
        "SURICATA_EVE_PATH",
        "ZEEK_CONN_PATH",
        mode="after"
    )
    @classmethod
    def resolve_relative_path(cls, v: str) -> str:
        if v and not os.path.isabs(v):
            return str((_PROJECT_ROOT / v).resolve())
        return v


settings = Settings()
