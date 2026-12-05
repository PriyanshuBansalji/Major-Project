from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.alert import Alert
from app.models.knowledge import AuditLog
from app.schemas.alert import AlertResponse, AlertUpdate
from app.services.rag.engine import RAGEngine
from app.services.llm.gemini import GeminiService

router = APIRouter()


@router.get("/alerts", response_model=List[AlertResponse])
def list_alerts(
    db: Session = Depends(get_db),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    status: Optional[str] = None,
    severity: Optional[str] = None,
    category: Optional[str] = None,
    search_ip: Optional[str] = None
):
    query = db.query(Alert)
    if status:
        query = query.filter(Alert.status == status)
    if severity:
        query = query.filter(Alert.severity == severity)
    if category:
        query = query.filter(Alert.category == category)
    if search_ip:
        query = query.filter(
            (Alert.src_ip.contains(search_ip)) | (Alert.dest_ip.contains(search_ip))
        )

    return query.order_by(Alert.created_at.desc()).offset(offset).limit(limit).all()


@router.get("/alerts/{alert_id}", response_model=AlertResponse)
def get_alert(alert_id: str, db: Session = Depends(get_db)):
    alert = db.query(Alert).filter(Alert.alert_id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert


@router.patch("/alerts/{alert_id}", response_model=AlertResponse)
def update_alert(alert_id: str, payload: AlertUpdate, db: Session = Depends(get_db)):
    alert = db.query(Alert).filter(Alert.alert_id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    old_status = alert.status
    if payload.status:
        alert.status = payload.status
    if payload.analyst_notes is not None:
        alert.analyst_notes = payload.analyst_notes
    if payload.assigned_analyst:
        alert.assigned_analyst = payload.assigned_analyst

    alert.updated_at = datetime.now(timezone.utc)

    # Record Audit Log
    audit = AuditLog(
        action="alert_status_update",
        target_type="alert",
        target_id=alert_id,
        details={"old_status": old_status, "new_status": alert.status, "notes": payload.analyst_notes},
        operator=payload.assigned_analyst or "Tier-1 Analyst"
    )
    db.add(audit)
    db.commit()
    db.refresh(alert)
    return alert


@router.post("/alerts/{alert_id}/investigate", response_model=AlertResponse)
async def investigate_alert_endpoint(alert_id: str, db: Session = Depends(get_db)):
    alert = db.query(Alert).filter(Alert.alert_id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    # 1. Retrieve RAG threat intelligence
    rag = RAGEngine.get_instance()
    search_query = f"{alert.title} {alert.category} port {alert.dest_port} {alert.protocol}"
    rag_results = rag.search(search_query, top_k=3)

    alert_dict = {
        "title": alert.title,
        "category": alert.category,
        "severity": alert.severity,
        "src_ip": alert.src_ip,
        "src_port": alert.src_port,
        "dest_ip": alert.dest_ip,
        "dest_port": alert.dest_port,
        "protocol": alert.protocol,
        "signature_evidence": alert.signature_evidence,
        "rule_evidence": alert.rule_evidence,
        "ml_evidence": alert.ml_evidence,
    }

    # 2. Invoke Gemini LLM service
    gemini = GeminiService()
    investigation = await gemini.investigate_alert(alert_dict, rag_results)

    # 3. Store structured outputs — convert lists to strings if needed
    def to_str(val):
        if isinstance(val, list):
            return "\n".join(f"• {item}" for item in val)
        return str(val) if val else None

    alert.llm_summary              = to_str(investigation.get("summary"))
    alert.alternative_explanations = to_str(investigation.get("benign_hypotheses"))
    alert.recommended_verification = to_str(investigation.get("verification_steps"))
    alert.defensive_actions        = to_str(investigation.get("defensive_actions"))
    alert.rag_references           = rag_results
    alert.investigation_timestamp  = datetime.now(timezone.utc)
    if alert.status == "New":
        alert.status = "Investigating"

    db.commit()
    db.refresh(alert)
    return alert

