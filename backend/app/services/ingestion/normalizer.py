import hashlib
import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from app.schemas.event import NetworkEventCreate

logger = logging.getLogger("netsentinel.normalizer")


class EventNormalizer:
    @staticmethod
    def compute_dedup_hash(sensor: str, ts: str, src_ip: str, src_port: Optional[int], 
                           dest_ip: str, dest_port: Optional[int], proto: str, extra: str = "") -> str:
        key = f"{sensor}|{ts}|{src_ip}:{src_port}->{dest_ip}:{dest_port}|{proto}|{extra}"
        return hashlib.sha256(key.encode("utf-8")).hexdigest()

    @classmethod
    def normalize_suricata(cls, raw: Dict[str, Any]) -> Optional[NetworkEventCreate]:
        try:
            event_type = raw.get("event_type")
            ts_str = raw.get("timestamp")
            if ts_str:
                try:
                    ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
                except Exception:
                    ts = datetime.now(timezone.utc)
            else:
                ts = datetime.now(timezone.utc)

            src_ip = raw.get("src_ip", "0.0.0.0")
            src_port = raw.get("src_port")
            dest_ip = raw.get("dest_ip", "0.0.0.0")
            dest_port = raw.get("dest_port")
            proto = raw.get("proto", "TCP").upper()
            
            sig_id = None
            sig_name = None
            severity = "info"
            is_suspicious = 0
            
            if event_type == "alert":
                alert_info = raw.get("alert", {})
                sig_id = str(alert_info.get("signature_id", ""))
                sig_name = alert_info.get("signature", "Suricata Alert")
                raw_sev = alert_info.get("severity", 3)
                is_suspicious = 1
                # Suricata severity: 1=Critical, 2=High, 3=Medium
                if raw_sev == 1:
                    severity = "critical"
                elif raw_sev == 2:
                    severity = "high"
                elif raw_sev == 3:
                    severity = "medium"
                else:
                    severity = "low"
            
            flow = raw.get("flow", {})
            duration = flow.get("age", 0.0) if flow else None
            src_bytes = flow.get("bytes_toserver") if flow else None
            dest_bytes = flow.get("bytes_toclient") if flow else None
            src_pkts = flow.get("pkts_toserver") if flow else None
            dest_pkts = flow.get("pkts_toclient") if flow else None
            
            dedup_hash = cls.compute_dedup_hash(
                sensor="suricata",
                ts=ts.isoformat(),
                src_ip=src_ip,
                src_port=src_port,
                dest_ip=dest_ip,
                dest_port=dest_port,
                proto=proto,
                extra=str(sig_id or raw.get("flow_id", ""))
            )
            
            event_id = f"evt-suri-{uuid.uuid4().hex[:12]}"

            return NetworkEventCreate(
                event_id=event_id,
                dedup_hash=dedup_hash,
                timestamp=ts,
                sensor="suricata",
                src_ip=src_ip,
                src_port=src_port,
                dest_ip=dest_ip,
                dest_port=dest_port,
                protocol=proto,
                service=raw.get("app_proto"),
                duration=duration,
                src_bytes=src_bytes,
                dest_bytes=dest_bytes,
                src_pkts=src_pkts,
                dest_pkts=dest_pkts,
                conn_state=None,
                is_suspicious=is_suspicious,
                signature_id=sig_id,
                signature_name=sig_name,
                severity=severity,
                raw_payload=raw
            )
        except Exception as e:
            logger.warning(f"Suricata normalization error: {e}")
            return None

    @classmethod
    def normalize_zeek(cls, raw: Dict[str, Any]) -> Optional[NetworkEventCreate]:
        try:
            # Zeek JSON conn.log format
            ts_val = raw.get("ts")
            if isinstance(ts_val, (int, float)):
                ts = datetime.fromtimestamp(ts_val, tz=timezone.utc)
            elif isinstance(ts_val, str):
                try:
                    ts = datetime.fromisoformat(ts_val.replace("Z", "+00:00"))
                except Exception:
                    ts = datetime.now(timezone.utc)
            else:
                ts = datetime.now(timezone.utc)

            # Zeek addresses can be in id.orig_h or direct orig_h
            id_block = raw.get("id", {})
            src_ip = id_block.get("orig_h") or raw.get("id.orig_h") or raw.get("orig_h", "0.0.0.0")
            src_port = id_block.get("orig_p") or raw.get("id.orig_p") or raw.get("orig_p")
            dest_ip = id_block.get("resp_h") or raw.get("id.resp_h") or raw.get("resp_h", "0.0.0.0")
            dest_port = id_block.get("resp_p") or raw.get("id.resp_p") or raw.get("resp_p")
            proto = str(raw.get("proto", "TCP")).upper()
            service = raw.get("service")
            if service == "-":
                service = None
                
            duration = raw.get("duration")
            if duration == "-":
                duration = 0.0
            elif duration is not None:
                duration = float(duration)
                
            orig_bytes = raw.get("orig_bytes")
            src_bytes = int(orig_bytes) if orig_bytes not in (None, "-") else None
            
            resp_bytes = raw.get("resp_bytes")
            dest_bytes = int(resp_bytes) if resp_bytes not in (None, "-") else None
            
            orig_pkts = raw.get("orig_pkts")
            src_pkts = int(orig_pkts) if orig_pkts not in (None, "-") else None
            
            resp_pkts = raw.get("resp_pkts")
            dest_pkts = int(resp_pkts) if resp_pkts not in (None, "-") else None
            
            conn_state = raw.get("conn_state")
            uid = raw.get("uid", uuid.uuid4().hex[:10])

            dedup_hash = cls.compute_dedup_hash(
                sensor="zeek",
                ts=ts.isoformat(),
                src_ip=src_ip,
                src_port=src_port,
                dest_ip=dest_ip,
                dest_port=dest_port,
                proto=proto,
                extra=str(uid)
            )

            event_id = f"evt-zeek-{uuid.uuid4().hex[:12]}"

            return NetworkEventCreate(
                event_id=event_id,
                dedup_hash=dedup_hash,
                timestamp=ts,
                sensor="zeek",
                src_ip=src_ip,
                src_port=int(src_port) if src_port else None,
                dest_ip=dest_ip,
                dest_port=int(dest_port) if dest_port else None,
                protocol=proto,
                service=service,
                duration=duration,
                src_bytes=src_bytes,
                dest_bytes=dest_bytes,
                src_pkts=src_pkts,
                dest_pkts=dest_pkts,
                conn_state=conn_state,
                is_suspicious=0,
                severity="info",
                raw_payload=raw
            )
        except Exception as e:
            logger.warning(f"Zeek normalization error: {e}")
            return None

