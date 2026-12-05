import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.logging import setup_logging
from app.db.init_db import init_db
from app.db.session import SessionLocal
from app.models.knowledge import KnowledgeDocument
from app.services.rag.engine import RAGEngine
from app.services.ingestion.monitor import ingestion_monitor
from app.api.v1.router import api_router
from app.api.websocket import router as ws_router

logger = setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing NetSentinel AI Database & Schemas...")
    init_db()

    # Pre-index default MITRE ATT&CK guidance if knowledge base is empty
    db = SessionLocal()
    try:
        doc_count = db.query(KnowledgeDocument).count()
        if doc_count == 0 and os.path.exists("./knowledge_base/mitre_att&ck_briefs.md"):
            with open("./knowledge_base/mitre_att&ck_briefs.md", "r", encoding="utf-8") as f:
                content = f.read()
            rag = RAGEngine.get_instance()
            doc_id = "doc-mitre-attack-01"
            chunks = rag.add_document(
                doc_id=doc_id,
                title="MITRE ATT&CK Intrusion Briefs & Detection Indicators",
                content=content,
                metadata={"filename": "mitre_att&ck_briefs.md", "source": "MITRE ATT&CK Framework"}
            )
            initial_doc = KnowledgeDocument(
                doc_id=doc_id,
                title="MITRE ATT&CK Intrusion Briefs & Detection Indicators",
                filename="mitre_att&ck_briefs.md",
                file_type="md",
                file_size=len(content.encode("utf-8")),
                chunk_count=chunks,
                status="indexed"
            )
            db.add(initial_doc)
            db.commit()
            logger.info("Initial MITRE ATT&CK knowledge base successfully indexed.")
    except Exception as e:
        logger.warning(f"Could not index initial knowledge base: {str(e)}")
    finally:
        db.close()

    # Start background ingestion / demo generator
    await ingestion_monitor.start()

    yield

    # Shutdown
    await ingestion_monitor.stop()


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="NetSentinel AI — Hybrid LLM-Based Intrusion Detection and Network Security Monitoring Platform",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Routers
app.include_router(api_router, prefix=settings.API_V1_STR)
app.include_router(ws_router)


@app.get("/")
def root():
    return {
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "mode": settings.NETSENTINEL_MODE,
        "docs_url": "/docs",
        "api_v1": settings.API_V1_STR
    }

