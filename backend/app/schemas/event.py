from datetime import datetime, timezone
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class NetworkEventBase(BaseModel):
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    sensor: str = Field(description="Sensor source: suricata, zeek, or synthetic")
    src_ip: str
    src_port: Optional[int] = None
    dest_ip: str
    dest_port: Optional[int] = None
    protocol: str = Field(default="TCP")
    service: Optional[str] = None
    
    duration: Optional[float] = None
    src_bytes: Optional[int] = None
    dest_bytes: Optional[int] = None
    src_pkts: Optional[int] = None
    dest_pkts: Optional[int] = None
    conn_state: Optional[str] = None
    
    is_suspicious: int = 0
    ml_predicted_label: Optional[str] = None
    ml_confidence: Optional[float] = None
    signature_id: Optional[str] = None
    signature_name: Optional[str] = None
    severity: str = "info"
    raw_payload: Optional[Dict[str, Any]] = None


class NetworkEventCreate(NetworkEventBase):
    event_id: str
    dedup_hash: str


class NetworkEventResponse(NetworkEventBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    event_id: str
    created_at: datetime
