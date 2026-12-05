from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.db.session import Base


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    alert_id = Column(String(64), unique=True, index=True)
    event_id = Column(String(64), ForeignKey("network_events.event_id"), nullable=True, index=True)
    
    title = Column(String(255), nullable=False)
    category = Column(String(64), index=True)  # DoS, Exploits, Reconnaissance, Malware, Generic, etc.
    severity = Column(String(16), default="medium", index=True)  # low, medium, high, critical
    status = Column(String(32), default="New", index=True)  # New, Investigating, Resolved, False Positive
    
    src_ip = Column(String(45), index=True)
    dest_ip = Column(String(45), index=True)
    src_port = Column(Integer, nullable=True)
    dest_port = Column(Integer, nullable=True)
    protocol = Column(String(16), nullable=True)
    
    # Evidence breakdown
    signature_evidence = Column(JSON, nullable=True)
    rule_evidence = Column(JSON, nullable=True)
    ml_evidence = Column(JSON, nullable=True)
    rag_references = Column(JSON, nullable=True)
    
    # LLM Investigation outputs
    llm_summary = Column(Text, nullable=True)
    alternative_explanations = Column(Text, nullable=True)
    recommended_verification = Column(Text, nullable=True)
    defensive_actions = Column(Text, nullable=True)
    investigation_timestamp = Column(DateTime, nullable=True)
    
    # Analyst interaction
    analyst_notes = Column(Text, nullable=True)
    assigned_analyst = Column(String(64), nullable=True)
    
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        Index("idx_alerts_status_sev", "status", "severity"),
        Index("idx_alerts_created", "created_at"),
    )

