from datetime import datetime, timezone, timedelta
from typing import List, Dict
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.session import get_db
from app.models.event import NetworkEvent
from app.models.alert import Alert
from app.schemas.overview import SystemOverviewResponse, OverviewKPIs, SensorStatus, TimeSeriesPoint, TopEntity
from app.core.config import settings
from app.services.ml.model import MLDetector
from app.services.ingestion.monitor import ingestion_monitor

router = APIRouter()


@router.get("/overview", response_model=SystemOverviewResponse)
def get_overview(db: Session = Depends(get_db)):
    total_events = db.query(NetworkEvent).count()
    total_alerts = db.query(Alert).count()
    critical_alerts = db.query(Alert).filter(Alert.severity == "critical").count()
    high_alerts = db.query(Alert).filter(Alert.severity == "high").count()
    suspicious_predictions = db.query(NetworkEvent).filter(NetworkEvent.is_suspicious == 1).count()
    normal_predictions = max(0, total_events - suspicious_predictions)

    ml_detector = MLDetector.get_instance()
    last_event = db.query(NetworkEvent).order_by(NetworkEvent.timestamp.desc()).first()
    last_inference_time = last_event.timestamp.isoformat() if last_event else None

    kpis = OverviewKPIs(
        total_events=total_events,
        total_alerts=total_alerts,
        critical_alerts=critical_alerts,
        high_alerts=high_alerts,
        normal_predictions=normal_predictions,
        suspicious_predictions=suspicious_predictions,
        active_mode=settings.NETSENTINEL_MODE,
        model_status="ready" if ml_detector.is_ready() else "degraded",
        last_inference_time=last_inference_time
    )

    # Sensor status
    sensors = [
        SensorStatus(
            sensor_name="Suricata EVE JSON",
            status="active" if settings.NETSENTINEL_MODE == "live" else ("demo" if settings.NETSENTINEL_MODE == "demo" else "offline"),
            path_configured=settings.SURICATA_EVE_PATH,
            last_event_time=last_inference_time,
            events_ingested=db.query(NetworkEvent).filter(NetworkEvent.sensor == "suricata").count(),
            errors_count=0
        ),
        SensorStatus(
            sensor_name="Zeek Connection Logs",
            status="active" if settings.NETSENTINEL_MODE == "live" else ("demo" if settings.NETSENTINEL_MODE == "demo" else "offline"),
            path_configured=settings.ZEEK_CONN_PATH,
            last_event_time=last_inference_time,
            events_ingested=db.query(NetworkEvent).filter(NetworkEvent.sensor == "zeek").count(),
            errors_count=0
        )
    ]

    # Time series (last 10 buckets)
    now = datetime.now(timezone.utc)
    traffic_history = []
    for i in range(9, -1, -1):
        bucket_start = now - timedelta(minutes=(i + 1) * 5)
        bucket_end = now - timedelta(minutes=i * 5)
        
        evt_cnt = db.query(NetworkEvent).filter(
            NetworkEvent.timestamp >= bucket_start,
            NetworkEvent.timestamp < bucket_end
        ).count()
        
        alt_cnt = db.query(Alert).filter(
            Alert.created_at >= bucket_start,
            Alert.created_at < bucket_end
        ).count()

        traffic_history.append(TimeSeriesPoint(
            timestamp=bucket_end.strftime("%H:%M"),
            event_count=evt_cnt,
            alert_count=alt_cnt
        ))

    # Category distribution
    cat_query = db.query(Alert.category, func.count(Alert.id)).group_by(Alert.category).all()
    category_distribution = {cat or "Other": count for cat, count in cat_query}
    if not category_distribution:
        category_distribution = {"Normal Flow": 1}

    # Severity distribution
    sev_query = db.query(Alert.severity, func.count(Alert.id)).group_by(Alert.severity).all()
    severity_distribution = {sev: count for sev, count in sev_query}

    # Top sources
    top_src_query = db.query(NetworkEvent.src_ip, func.count(NetworkEvent.id)).group_by(NetworkEvent.src_ip).order_by(func.count(NetworkEvent.id).desc()).limit(5).all()
    top_sources = [
        TopEntity(
            ip=ip,
            count=count,
            alerts_triggered=db.query(Alert).filter(Alert.src_ip == ip).count()
        )
        for ip, count in top_src_query
    ]

    # Top destinations
    top_dst_query = db.query(NetworkEvent.dest_ip, func.count(NetworkEvent.id)).group_by(NetworkEvent.dest_ip).order_by(func.count(NetworkEvent.id).desc()).limit(5).all()
    top_destinations = [
        TopEntity(
            ip=ip,
            count=count,
            alerts_triggered=db.query(Alert).filter(Alert.dest_ip == ip).count()
        )
        for ip, count in top_dst_query
    ]

    return SystemOverviewResponse(
        kpis=kpis,
        sensors=sensors,
        traffic_history=traffic_history,
        category_distribution=category_distribution,
        severity_distribution=severity_distribution,
        top_sources=top_sources,
        top_destinations=top_destinations,
        recent_ingestion_errors=ingestion_monitor.recent_errors[-10:] if hasattr(ingestion_monitor, 'recent_errors') else []
    )

