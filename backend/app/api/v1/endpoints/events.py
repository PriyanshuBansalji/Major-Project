from typing import List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.event import NetworkEvent
from app.schemas.event import NetworkEventResponse
from app.services.ingestion.ip_info import get_org_short

router = APIRouter()


def _enrich_event(evt: NetworkEvent) -> dict:
    """Add org names to event dict for display."""
    d = {c.name: getattr(evt, c.name) for c in evt.__table__.columns}
    d["src_org"]  = get_org_short(str(evt.src_ip  or ""))
    d["dest_org"] = get_org_short(str(evt.dest_ip or ""))
    return d


@router.get("/events")
def list_events(
    db: Session = Depends(get_db),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    sensor: Optional[str] = None,
    protocol: Optional[str] = None,
    severity: Optional[str] = None,
    is_suspicious: Optional[int] = None,
    search_ip: Optional[str] = None
):
    query = db.query(NetworkEvent)
    if sensor:
        query = query.filter(NetworkEvent.sensor == sensor)
    if protocol:
        query = query.filter(NetworkEvent.protocol == protocol.upper())
    if severity:
        query = query.filter(NetworkEvent.severity == severity)
    if is_suspicious is not None:
        query = query.filter(NetworkEvent.is_suspicious == is_suspicious)
    if search_ip:
        query = query.filter(
            (NetworkEvent.src_ip.contains(search_ip)) |
            (NetworkEvent.dest_ip.contains(search_ip))
        )

    events = query.order_by(NetworkEvent.timestamp.desc()).offset(offset).limit(limit).all()
    return [_enrich_event(e) for e in events]


@router.get("/events/{event_id}")
def get_event(event_id: str, db: Session = Depends(get_db)):
    event = db.query(NetworkEvent).filter(NetworkEvent.event_id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Network event not found")
    return _enrich_event(event)
