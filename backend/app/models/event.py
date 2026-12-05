from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON, Index
from app.db.session import Base


class NetworkEvent(Base):
    __tablename__ = "network_events"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    event_id = Column(String(64), unique=True, index=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    sensor = Column(String(32), index=True)  # suricata, zeek, synthetic
    
    src_ip = Column(String(45), index=True)
    src_port = Column(Integer, nullable=True)
    dest_ip = Column(String(45), index=True)
    dest_port = Column(Integer, nullable=True)
    
    protocol = Column(String(16), index=True)  # TCP, UDP, ICMP, etc.
    service = Column(String(32), nullable=True)  # http, dns, ssh, ssl, etc.
    
    duration = Column(Float, nullable=True)
    src_bytes = Column(Integer, nullable=True)
    dest_bytes = Column(Integer, nullable=True)
    src_pkts = Column(Integer, nullable=True)
    dest_pkts = Column(Integer, nullable=True)
    conn_state = Column(String(32), nullable=True)
    
    # Classification / Enrichment
    is_suspicious = Column(Integer, default=0, index=True)  # 0: normal, 1: suspicious
    ml_predicted_label = Column(String(64), nullable=True)
    ml_confidence = Column(Float, nullable=True)
    
    signature_id = Column(String(64), nullable=True)
    signature_name = Column(String(255), nullable=True)
    severity = Column(String(16), default="info", index=True)  # info, low, medium, high, critical
    
    raw_payload = Column(JSON, nullable=True)
    dedup_hash = Column(String(64), unique=True, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        Index("idx_events_lookup", "timestamp", "sensor", "severity"),
        Index("idx_events_ip", "src_ip", "dest_ip"),
    )

