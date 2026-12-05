import os
from fastapi import APIRouter
from app.core.config import settings

router = APIRouter()


@router.get("/sensors")
def get_sensors():
    suri_exists = os.path.exists(settings.SURICATA_EVE_PATH)
    zeek_exists = os.path.exists(settings.ZEEK_CONN_PATH)
    
    return [
        {
            "id": "sensor-suricata",
            "name": "Suricata IDS Engine",
            "type": "Signature-based Network IDS",
            "format": "EVE JSON",
            "configured_path": settings.SURICATA_EVE_PATH,
            "file_accessible": suri_exists,
            "status": "Active" if suri_exists else "Idle / Waiting for log feed",
            "mode": settings.NETSENTINEL_MODE
        },
        {
            "id": "sensor-zeek",
            "name": "Zeek Network Security Monitor",
            "type": "Protocol Telemetry & Connection State",
            "format": "JSON conn.log",
            "configured_path": settings.ZEEK_CONN_PATH,
            "file_accessible": zeek_exists,
            "status": "Active" if zeek_exists else "Idle / Waiting for log feed",
            "mode": settings.NETSENTINEL_MODE
        }
    ]

