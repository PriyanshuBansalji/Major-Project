from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, ConfigDict


class AlertBase(BaseModel):
    title: str
    category: str = "Generic"
    severity: str = "medium"  # low, medium, high, critical
    status: str = "New"  # New, Investigating, Resolved, False Positive
    
    src_ip: str
    dest_ip: str
    src_port: Optional[int] = None
    dest_port: Optional[int] = None
    protocol: Optional[str] = None
    
    signature_evidence: Optional[Dict[str, Any]] = None
    rule_evidence: Optional[Dict[str, Any]] = None
    ml_evidence: Optional[Dict[str, Any]] = None
    rag_references: Optional[List[Dict[str, Any]]] = None
    
    llm_summary: Optional[str] = None
    alternative_explanations: Optional[str] = None
    recommended_verification: Optional[str] = None
    defensive_actions: Optional[str] = None
    
    analyst_notes: Optional[str] = None
    assigned_analyst: Optional[str] = None


class AlertCreate(AlertBase):
    alert_id: str
    event_id: Optional[str] = None


class AlertUpdate(BaseModel):
    status: Optional[str] = Field(None, pattern="^(New|Investigating|Resolved|False Positive)$")
    analyst_notes: Optional[str] = None
    assigned_analyst: Optional[str] = None


class AlertResponse(AlertBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    alert_id: str
    event_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    investigation_timestamp: Optional[datetime] = None
