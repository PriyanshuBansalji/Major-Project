from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime, Text, JSON
from app.db.session import Base


class KnowledgeDocument(Base):
    __tablename__ = "knowledge_documents"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    doc_id = Column(String(64), unique=True, index=True)
    title = Column(String(255), nullable=False)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(16), nullable=False)  # pdf, txt, md
    file_size = Column(Integer, default=0)
    chunk_count = Column(Integer, default=0)
    status = Column(String(32), default="indexed")  # indexed, error, processing
    error_message = Column(Text, nullable=True)
    metadata_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    action = Column(String(64), nullable=False)  # alert_status_change, note_added, doc_uploaded, etc.
    target_type = Column(String(32), nullable=False)  # alert, document, model, system
    target_id = Column(String(64), nullable=True)
    details = Column(JSON, nullable=True)
    operator = Column(String(64), default="Analyst")
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)

