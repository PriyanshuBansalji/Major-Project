from typing import Dict, Any, Tuple, Optional
import pandas as pd
import numpy as np

# Core UNSW-NB15 feature schema selected for reliable network flow classification
EXPECTED_FEATURES = [
    "dur", "proto", "service", "state", "spkts", "dpkts",
    "sbytes", "dbytes", "sttl", "dttl", "sload", "dload",
    "smean", "dmean", "ct_srv_src", "ct_state_ttl", "ct_dst_src_ltm"
]

PROTO_MAPPING = {"tcp": 1, "udp": 2, "icmp": 3, "arp": 4}
SERVICE_MAPPING = {"-": 0, "http": 1, "dns": 2, "ftp": 3, "smtp": 4, "ssh": 5, "ssl": 6, "smb": 7}
STATE_MAPPING = {"FIN": 1, "CON": 2, "INT": 3, "REQ": 4, "RST": 5, "ACC": 6}


class FeatureCompatibilityLayer:
    """
    Explicit feature compatibility layer.
    Ensures live or synthetic telemetry contains required flow metrics before feeding into the ML model.
    If required metrics are missing, returns an explicit warning/incompatibility status.
    """

    @classmethod
    def extract_from_event(cls, event: Any) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
        # Need minimum flow data for reliable ML prediction
        if event.src_bytes is None or event.src_pkts is None:
            return None, "ML prediction unavailable: compatible feature mapping or model not configured (flow volume metrics missing)."

        # Single packets are not reliable for flow-based ML prediction
        if event.src_pkts < 3:
            return None, "Single packet — insufficient flow data for ML prediction."

        dur = float(event.duration or 0.0)
        sbytes = int(event.src_bytes or 0)
        dbytes = int(event.dest_bytes or 0)
        spkts = int(event.src_pkts or 1)
        dpkts = int(event.dest_pkts or 0)

        # Derived UNSW-NB15 metrics
        smean = sbytes / spkts if spkts > 0 else 0.0
        dmean = dbytes / dpkts if dpkts > 0 else 0.0
        sload = (sbytes * 8.0 / dur) if dur > 0 else 0.0
        dload = (dbytes * 8.0 / dur) if dur > 0 else 0.0

        proto_val = str(event.protocol or "tcp").lower()
        service_val = str(event.service or "-").lower()
        state_val = str(event.conn_state or "FIN").upper()

        data = {
            "dur": [dur],
            "proto": [PROTO_MAPPING.get(proto_val, 0)],
            "service": [SERVICE_MAPPING.get(service_val, 0)],
            "state": [STATE_MAPPING.get(state_val, 0)],
            "spkts": [spkts],
            "dpkts": [dpkts],
            "sbytes": [sbytes],
            "dbytes": [dbytes],
            "sttl": [64],
            "dttl": [64],
            "sload": [sload],
            "dload": [dload],
            "smean": [smean],
            "dmean": [dmean],
            "ct_srv_src": [1],
            "ct_state_ttl": [0],
            "ct_dst_src_ltm": [1],
        }

        df = pd.DataFrame(data)
        return df, None

    @classmethod
    def extract_from_dict(cls, row: Dict[str, Any]) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
        try:
            dur = float(row.get("dur", 0.0))
            proto_val = str(row.get("proto", "tcp")).lower()
            service_val = str(row.get("service", "-")).lower()
            state_val = str(row.get("state", "FIN")).upper()
            
            spkts = int(row.get("spkts", 1))
            dpkts = int(row.get("dpkts", 0))
            sbytes = int(row.get("sbytes", 0))
            dbytes = int(row.get("dbytes", 0))
            
            smean = float(row.get("smean", sbytes / spkts if spkts > 0 else 0))
            dmean = float(row.get("dmean", dbytes / dpkts if dpkts > 0 else 0))
            sload = float(row.get("sload", (sbytes * 8.0 / dur) if dur > 0 else 0))
            dload = float(row.get("dload", (dbytes * 8.0 / dur) if dur > 0 else 0))

            data = {
                "dur": [dur],
                "proto": [PROTO_MAPPING.get(proto_val, 0)],
                "service": [SERVICE_MAPPING.get(service_val, 0)],
                "state": [STATE_MAPPING.get(state_val, 0)],
                "spkts": [spkts],
                "dpkts": [dpkts],
                "sbytes": [sbytes],
                "dbytes": [dbytes],
                "sttl": [int(row.get("sttl", 64))],
                "dttl": [int(row.get("dttl", 64))],
                "sload": [sload],
                "dload": [dload],
                "smean": [smean],
                "dmean": [dmean],
                "ct_srv_src": [int(row.get("ct_srv_src", 1))],
                "ct_state_ttl": [int(row.get("ct_state_ttl", 0))],
                "ct_dst_src_ltm": [int(row.get("ct_dst_src_ltm", 1))],
            }
            return pd.DataFrame(data), None
        except Exception as e:
            return None, f"Feature extraction failed: {str(e)}"

