import os
from fastapi import APIRouter
from app.core.config import settings
from app.services.ml.model import MLDetector
from app.services.rag.engine import RAGEngine
from app.services.llm.gemini import GeminiService

router = APIRouter()


@router.get("/health")
def get_health():
    ml_detector = MLDetector.get_instance()
    rag_engine = RAGEngine.get_instance()
    gemini_svc = GeminiService()

    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "mode": settings.NETSENTINEL_MODE,
        "environment": settings.ENVIRONMENT,
        "subsystems": {
            "database": "sqlite_connected" if "sqlite" in settings.DATABASE_URL else "postgres_configured",
            "ml_model": "loaded" if ml_detector.is_ready() else "degraded",
            "rag_vector_db": "chromadb_active" if rag_engine.is_chroma_active else "memory_fallback_active",
            "gemini_llm": "configured" if gemini_svc.is_configured() else "api_key_not_set"
        }
    }

