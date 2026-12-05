from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class SensorStatus(BaseModel):
    sensor_name: str
    status: str  # active, idle, offline, demo
    path_configured: Optional[str] = None
    last_event_time: Optional[str] = None
    events_ingested: int
    errors_count: int


class OverviewKPIs(BaseModel):
    total_events: int
    total_alerts: int
    critical_alerts: int
    high_alerts: int
    normal_predictions: int
    suspicious_predictions: int
    active_mode: str  # demo, offline, live
    model_status: str  # ready, degraded, unavailable
    last_inference_time: Optional[str] = None


class TimeSeriesPoint(BaseModel):
    timestamp: str
    event_count: int
    alert_count: int


class TopEntity(BaseModel):
    ip: str
    count: int
    alerts_triggered: int


class SystemOverviewResponse(BaseModel):
    kpis: OverviewKPIs
    sensors: List[SensorStatus]
    traffic_history: List[TimeSeriesPoint]
    category_distribution: Dict[str, int]
    severity_distribution: Dict[str, int]
    top_sources: List[TopEntity]
    top_destinations: List[TopEntity]
    recent_ingestion_errors: List[str]

