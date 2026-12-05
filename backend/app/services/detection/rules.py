from typing import Optional, Dict, Any, List
from datetime import datetime, timezone
from app.schemas.event import NetworkEventCreate

# Private/local IP ranges — alerts on these are mostly false positives
PRIVATE_PREFIXES = ("192.168.", "10.", "172.16.", "172.17.", "172.18.",
                    "172.19.", "172.20.", "172.30.", "172.31.", "127.", "169.254.")


def _is_private(ip: str) -> bool:
    return any(ip.startswith(p) for p in PRIVATE_PREFIXES)


class RuleEngine:
    """
    Rule-based detection engine.
    Tuned for real home/office networks — avoids false positives on normal traffic.
    """

    @classmethod
    def evaluate(cls, event: NetworkEventCreate) -> Optional[Dict[str, Any]]:
        findings = []
        rule_severity = "info"

        # ── Rule 1: Sensitive Port Probing ───────────────────────────────────
        # Only alert if destination is NOT a local/private IP
        # (Windows uses 445 internally — no need to alert on local SMB)
        sensitive_ports = {
            445:  ("SMB / Remote Service Probe",          "high",   "Exploitation"),
            3389: ("RDP Remote Desktop Access Probe",      "medium", "Reconnaissance"),
            22:   ("SSH Brute-Force / Probe",              "medium", "Reconnaissance"),
            23:   ("Telnet Unencrypted Access Attempt",    "high",   "Insecure Protocol"),
            1433: ("MS SQL Server Probe",                  "high",   "Database Probe"),
            3306: ("MySQL Server Access Attempt",          "medium", "Database Probe"),
        }

        if event.dest_port in sensitive_ports and not _is_private(str(event.dest_ip)):
            rule_name, sev, cat = sensitive_ports[event.dest_port]
            findings.append({
                "rule_id":     f"RULE-PORT-{event.dest_port}",
                "rule_name":   rule_name,
                "category":    cat,
                "severity":    sev,
                "description": (
                    f"External destination port {event.dest_port} is a sensitive protocol target "
                    f"frequently used for unauthorized access or lateral movement."
                )
            })
            rule_severity = max(rule_severity, sev, key=cls._severity_rank)

        # ── Rule 2: Large Outbound Data Transfer (Exfiltration) ──────────────
        # Threshold raised to 100MB to avoid false positives on normal browsing/streaming
        EXFIL_THRESHOLD = 100_000_000  # 100 MB

        if event.src_bytes and event.src_bytes > EXFIL_THRESHOLD:
            # Only flag if destination is external
            if not _is_private(str(event.dest_ip)):
                findings.append({
                    "rule_id":     "RULE-EXFIL-01",
                    "rule_name":   "Potential Data Exfiltration / Large Outbound Transfer",
                    "category":    "Exfiltration",
                    "severity":    "high",
                    "description": (
                        f"Event transferred {event.src_bytes / 1_000_000:.1f} MB outbound to external IP "
                        f"{event.dest_ip}, exceeding threshold ({EXFIL_THRESHOLD // 1_000_000}MB)."
                    )
                })
                rule_severity = max(rule_severity, "high", key=cls._severity_rank)

        # ── Rule 3: SYN Flood / Port Scan ────────────────────────────────────
        # Zero duration + very high packet volume = scan or flood
        # Raised packet threshold to reduce false positives
        if (event.duration is not None and event.duration < 0.001) and \
           (event.src_pkts and event.src_pkts > 200):
            findings.append({
                "rule_id":     "RULE-FLOOD-01",
                "rule_name":   "Rapid Connection Burst / Potential SYN Flood or Port Scan",
                "category":    "Denial of Service",
                "severity":    "critical",
                "description": (
                    f"High packet volume ({event.src_pkts} pkts) in sub-millisecond duration — "
                    f"characteristic of SYN flooding or high-speed port scanning."
                )
            })
            rule_severity = "critical"

        # ── Rule 4: Telnet / Unencrypted Remote Access ───────────────────────
        if event.dest_port == 23:
            findings.append({
                "rule_id":     "RULE-TELNET-01",
                "rule_name":   "Telnet Unencrypted Remote Access",
                "category":    "Insecure Protocol",
                "severity":    "high",
                "description": "Telnet transmits credentials in plaintext. Use SSH instead."
            })
            rule_severity = max(rule_severity, "high", key=cls._severity_rank)

        if not findings:
            return None

        return {
            "matched_rules_count": len(findings),
            "highest_severity":    rule_severity,
            "findings":            findings
        }

    @staticmethod
    def _severity_rank(sev: str) -> int:
        return {"info": 0, "low": 1, "medium": 2, "high": 3, "critical": 4}.get(sev.lower(), 0)
