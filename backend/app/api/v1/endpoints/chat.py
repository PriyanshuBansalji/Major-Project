from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.alert import Alert
from app.schemas.knowledge import ChatRequest, ChatResponse
from app.services.rag.engine import RAGEngine
from app.services.llm.gemini import GeminiService

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat_analyst(payload: ChatRequest, db: Session = Depends(get_db)):
    alert_context = None
    if payload.alert_id:
        alert = db.query(Alert).filter(Alert.alert_id == payload.alert_id).first()
        if alert:
            alert_context = {
                "alert_id": alert.alert_id,
                "title": alert.title,
                "category": alert.category,
                "severity": alert.severity,
                "source": f"{alert.src_ip}:{alert.src_port}",
                "destination": f"{alert.dest_ip}:{alert.dest_port}",
                "protocol": alert.protocol,
                "signature_evidence": alert.signature_evidence,
                "rule_evidence": alert.rule_evidence,
                "ml_evidence": alert.ml_evidence,
                "status": alert.status
            }

    # Retrieve RAG references
    rag = RAGEngine.get_instance()
    rag_results = rag.search(payload.query, top_k=3)

    gemini = GeminiService()
    chat_result = await gemini.chat_analysis(
        query=payload.query,
        alert_context=alert_context,
        rag_references=rag_results
    )

    return ChatResponse(
        answer=chat_result["answer"],
        references=chat_result["references"],
        telemetry_grounding=chat_result["telemetry_grounding"],
        uncertainty_note=chat_result.get("uncertainty_note")
    )

