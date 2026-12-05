import random
import uuid
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any
from app.schemas.event import NetworkEventCreate
from app.services.ingestion.normalizer import EventNormalizer


DEMO_PROFILES = [
    {
        "type": "normal_web",
        "title": "Normal HTTPS Browsing",
        "category": "Normal Traffic",
        "src_ip": "192.168.1.102",
        "dest_ip": "142.250.190.46",
        "dest_port": 443,
        "protocol": "TCP",
        "service": "ssl",
        "duration_range": (0.05, 1.2),
        "sbytes_range": (500, 3000),
        "dbytes_range": (2000, 45000),
        "spkts_range": (6, 20),
        "dpkts_range": (8, 30),
        "severity": "info",
        "is_suspicious": 0
    },
    {
        "type": "normal_dns",
        "title": "Standard DNS Resolution",
        "category": "Normal Traffic",
        "src_ip": "192.168.1.115",
        "dest_ip": "1.1.1.1",
        "dest_port": 53,
        "protocol": "UDP",
        "service": "dns",
        "duration_range": (0.01, 0.05),
        "sbytes_range": (68, 120),
        "dbytes_range": (140, 350),
        "spkts_range": (1, 2),
        "dpkts_range": (1, 2),
        "severity": "info",
        "is_suspicious": 0
    },
    {
        "type": "ssh_brute",
        "title": "ET SCAN Suspicious inbound SSH Port 22 Brute-Force",
        "category": "Reconnaissance / Credential Access",
        "src_ip": "185.220.101.5",
        "dest_ip": "10.0.0.22",
        "dest_port": 22,
        "protocol": "TCP",
        "service": "ssh",
        "duration_range": (2.0, 8.5),
        "sbytes_range": (2500, 8000),
        "dbytes_range": (1200, 3000),
        "spkts_range": (25, 60),
        "dpkts_range": (18, 45),
        "severity": "high",
        "sig_id": "2001219",
        "sig_name": "ET SCAN Suspicious inbound to SSH port 22 (SSH Brute Force)",
        "is_suspicious": 1
    },
    {
        "type": "eternalblue_exploit",
        "title": "ET EXPLOIT Possible EternalBlue SMB Remote Code Execution",
        "category": "Attempted Administrator Privilege Gain",
        "src_ip": "192.168.1.189",
        "dest_ip": "10.0.0.5",
        "dest_port": 445,
        "protocol": "TCP",
        "service": "smb",
        "duration_range": (1.1, 3.5),
        "sbytes_range": (3500, 9000),
        "dbytes_range": (1100, 2500),
        "spkts_range": (14, 30),
        "dpkts_range": (10, 22),
        "severity": "critical",
        "sig_id": "2024217",
        "sig_name": "ET EXPLOIT Possible EternalBlue SMB Remote Code Execution Attempt",
        "is_suspicious": 1
    },
    {
        "type": "data_exfil",
        "title": "Massive Outbound Data Exfiltration Transfer",
        "category": "Exfiltration",
        "src_ip": "10.0.0.88",
        "dest_ip": "91.240.118.12",
        "dest_port": 8443,
        "protocol": "TCP",
        "service": "ssl",
        "duration_range": (12.0, 45.0),
        "sbytes_range": (8_500_000, 24_000_000),
        "dbytes_range": (2000, 15000),
        "spkts_range": (6000, 18000),
        "dpkts_range": (200, 800),
        "severity": "high",
        "is_suspicious": 1
    },
    {
        "type": "syn_scan",
        "title": "Rapid SYN Stealth Port Scan",
        "category": "Reconnaissance",
        "src_ip": "192.168.1.240",
        "dest_ip": "10.0.0.1",
        "dest_port": 3389,
        "protocol": "TCP",
        "service": None,
        "duration_range": (0.0001, 0.0008),
        "sbytes_range": (44, 44),
        "dbytes_range": (0, 0),
        "spkts_range": (60, 120),
        "dpkts_range": (0, 0),
        "severity": "medium",
        "sig_id": "2010935",
        "sig_name": "ET SCAN Potential Nmap SYN Stealth Scan",
        "is_suspicious": 1
    }
]


class DemoEventGenerator:
    @classmethod
    def generate_event(cls, profile_idx: int = None, ts: datetime = None) -> NetworkEventCreate:
        if profile_idx is None:
            # 70% normal, 30% attack
            if random.random() < 0.70:
                p = random.choice([DEMO_PROFILES[0], DEMO_PROFILES[1]])
            else:
                p = random.choice(DEMO_PROFILES[2:])
        else:
            p = DEMO_PROFILES[profile_idx % len(DEMO_PROFILES)]

        event_time = ts or datetime.now(timezone.utc)
        dur = round(random.uniform(*p["duration_range"]), 4)
        sbytes = random.randint(*p["sbytes_range"])
        dbytes = random.randint(*p["dbytes_range"])
        spkts = random.randint(*p["spkts_range"])
        dpkts = random.randint(*p["dpkts_range"])
        src_port = random.randint(30000, 65000)

        dedup_hash = EventNormalizer.compute_dedup_hash(
            sensor="synthetic",
            ts=event_time.isoformat(),
            src_ip=p["src_ip"],
            src_port=src_port,
            dest_ip=p["dest_ip"],
            dest_port=p["dest_port"],
            proto=p["protocol"],
            extra=p.get("sig_id", str(uuid.uuid4()))
        )

        event_id = f"evt-demo-{uuid.uuid4().hex[:12]}"

        raw_payload = {
            "demo_generated": True,
            "simulation_note": "Synthetic SOC validation event for Demo Mode. Clearly labeled.",
            "profile": p["type"]
        }
        if p.get("sig_id"):
            raw_payload["alert"] = {
                "signature_id": p["sig_id"],
                "signature": p["sig_name"],
                "category": p["category"]
            }

        return NetworkEventCreate(
            event_id=event_id,
            dedup_hash=dedup_hash,
            timestamp=event_time,
            sensor="synthetic",
            src_ip=p["src_ip"],
            src_port=src_port,
            dest_ip=p["dest_ip"],
            dest_port=p["dest_port"],
            protocol=p["protocol"],
            service=p.get("service"),
            duration=dur,
            src_bytes=sbytes,
            dest_bytes=dbytes,
            src_pkts=spkts,
            dest_pkts=dpkts,
            conn_state="SF" if p["is_suspicious"] == 0 else "S0",
            is_suspicious=p["is_suspicious"],
            signature_id=p.get("sig_id"),
            signature_name=p.get("sig_name"),
            severity=p["severity"],
            raw_payload=raw_payload
        )

    @classmethod
    def seed_initial_demo_data(cls, db, count: int = 30):
        from app.services.detection.correlation import AlertCorrelationEngine
        from app.models.event import NetworkEvent
        
        existing_count = db.query(NetworkEvent).count()
        if existing_count >= 10:
            return  # Already seeded
            
        base_time = datetime.now(timezone.utc) - timedelta(minutes=45)
        for i in range(count):
            t = base_time + timedelta(seconds=i * 90)
            evt_data = cls.generate_event(profile_idx=i, ts=t)
            AlertCorrelationEngine.process_event(db, evt_data)

