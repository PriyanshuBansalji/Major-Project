import uuid
from datetime import datetime, timezone
from typing import Optional
from app.schemas.event import NetworkEventCreate
from app.services.ingestion.normalizer import EventNormalizer

# Scapy is optional — only needed for live packet capture mode
try:
    from scapy.all import IP, TCP, UDP, ICMP
    SCAPY_AVAILABLE = True
except ImportError:
    SCAPY_AVAILABLE = False
    IP = TCP = UDP = ICMP = None  # type: ignore

# Well-known port → service name
SERVICE_PORTS = {
    80: "http",
    443: "ssl",
    53: "dns",
    22: "ssh",
    21: "ftp",
    23: "telnet",
    25: "smtp",
    110: "pop3",
    143: "imap",
    3389: "rdp",
    445: "smb",
    139: "netbios",
    8080: "http-proxy",
    3306: "mysql",
    5432: "postgresql",
    6379: "redis",
    27017: "mongodb",
    8443: "https-alt",
    993: "imaps",
    587: "smtp-submission",
    1194: "openvpn",
}


class LivePacketSniffer:

    @staticmethod
    def is_available() -> bool:
        return SCAPY_AVAILABLE

    @staticmethod
    def packet_to_event(pkt) -> Optional[NetworkEventCreate]:
        if not SCAPY_AVAILABLE or IP is None:
            return None
        if IP not in pkt:
            return None

        ip_layer = pkt[IP]
        src_ip   = ip_layer.src
        dest_ip  = ip_layer.dst
        pkt_len  = len(pkt)
        ttl      = int(getattr(ip_layer, "ttl", 64))

        proto      = "OTHER"
        src_port   = None
        dest_port  = None
        conn_state = "CON"
        service    = None

        if TCP is not None and TCP in pkt:
            proto     = "TCP"
            tcp       = pkt[TCP]
            src_port  = tcp.sport
            dest_port = tcp.dport
            flags     = str(tcp.flags)
            if "S" in flags and "A" not in flags:
                conn_state = "S0"
            elif "S" in flags and "A" in flags:
                conn_state = "SA"
            elif "F" in flags:
                conn_state = "SF"
            elif "R" in flags:
                conn_state = "RST"
            else:
                conn_state = "CON"

        elif UDP is not None and UDP in pkt:
            proto     = "UDP"
            udp       = pkt[UDP]
            src_port  = udp.sport
            dest_port = udp.dport
            conn_state = "CON"

        elif ICMP is not None and ICMP in pkt:
            proto      = "ICMP"
            conn_state = "ECO"

        # Identify well-known service
        if dest_port in SERVICE_PORTS:
            service = SERVICE_PORTS[dest_port]
        elif src_port in SERVICE_PORTS:
            service = SERVICE_PORTS[src_port]

        # Determine severity based on port / flags
        severity = "info"
        if dest_port in (22, 23, 445, 3389, 1433, 3306):
            severity = "medium"
        if conn_state == "S0":          # SYN only — possible scan
            severity = "medium"

        ts = datetime.now(timezone.utc)
        event_id = f"evt-live-{uuid.uuid4().hex[:12]}"

        # Include uuid fragment so each packet gets unique hash
        dedup_hash = EventNormalizer.compute_dedup_hash(
            sensor="live_interface",
            ts=ts.isoformat(),
            src_ip=src_ip,
            src_port=src_port,
            dest_ip=dest_ip,
            dest_port=dest_port,
            proto=proto,
            extra=f"{pkt_len}_{conn_state}_{uuid.uuid4().hex[:8]}"
        )

        return NetworkEventCreate(
            event_id=event_id,
            dedup_hash=dedup_hash,
            timestamp=ts,
            sensor="live_interface",
            src_ip=src_ip,
            src_port=src_port,
            dest_ip=dest_ip,
            dest_port=dest_port,
            protocol=proto,
            service=service,
            duration=0.0,
            src_bytes=pkt_len,
            dest_bytes=0,
            src_pkts=1,
            dest_pkts=0,
            conn_state=conn_state,
            is_suspicious=0,
            severity=severity,
            raw_payload={
                "sttl": ttl,
                "sbytes": pkt_len,
                "dbytes": 0,
                "spkts": 1,
                "dpkts": 0,
                "proto": proto.lower(),
                "state": conn_state,
                "service": service or "-"
            }
        )
