from app.services.detection.rules import RuleEngine
from app.schemas.event import NetworkEventCreate


def test_rule_sensitive_port_probe_external():
    """Port 445 to an EXTERNAL IP must trigger alert."""
    evt = NetworkEventCreate(
        event_id="test-1",
        dedup_hash="h1",
        sensor="synthetic",
        src_ip="192.168.1.50",
        dest_ip="203.0.113.5",   # external IP
        dest_port=445,
        protocol="TCP"
    )
    res = RuleEngine.evaluate(evt)
    assert res is not None
    assert res["matched_rules_count"] >= 1
    assert res["highest_severity"] == "high"
    assert any("SMB" in f["rule_name"] for f in res["findings"])


def test_rule_sensitive_port_probe_internal_no_alert():
    """Port 445 to a LOCAL/private IP must NOT trigger alert (Windows uses SMB internally)."""
    evt = NetworkEventCreate(
        event_id="test-1b",
        dedup_hash="h1b",
        sensor="synthetic",
        src_ip="192.168.1.50",
        dest_ip="192.168.1.5",   # private IP — no alert
        dest_port=445,
        protocol="TCP"
    )
    res = RuleEngine.evaluate(evt)
    assert res is None


def test_rule_high_data_exfiltration():
    """100MB+ outbound to external IP must trigger exfiltration alert."""
    evt = NetworkEventCreate(
        event_id="test-2",
        dedup_hash="h2",
        sensor="synthetic",
        src_ip="10.0.0.50",
        dest_ip="198.51.100.1",   # external IP
        dest_port=8080,
        protocol="TCP",
        src_bytes=120_000_000     # 120MB > 100MB threshold
    )
    res = RuleEngine.evaluate(evt)
    assert res is not None
    assert any("Exfiltration" in f["category"] for f in res["findings"])


def test_rule_normal_browsing_no_alert():
    """Normal HTTPS browsing must NOT trigger any alert."""
    evt = NetworkEventCreate(
        event_id="test-3",
        dedup_hash="h3",
        sensor="synthetic",
        src_ip="192.168.1.10",
        dest_ip="142.250.190.46",  # Google
        dest_port=443,
        protocol="TCP",
        src_bytes=5_000_000,       # 5MB — below 100MB threshold now
        duration=0.5
    )
    res = RuleEngine.evaluate(evt)
    assert res is None


def test_rule_dns_no_alert():
    """DNS queries to 1.1.1.1 must NOT trigger alert."""
    evt = NetworkEventCreate(
        event_id="test-4",
        dedup_hash="h4",
        sensor="synthetic",
        src_ip="192.168.1.10",
        dest_ip="1.1.1.1",
        dest_port=53,
        protocol="UDP",
        src_bytes=100,
        duration=0.01
    )
    res = RuleEngine.evaluate(evt)
    assert res is None


def test_rule_youtube_streaming_no_alert():
    """50MB YouTube stream must NOT trigger exfiltration alert."""
    evt = NetworkEventCreate(
        event_id="test-5",
        dedup_hash="h5",
        sensor="synthetic",
        src_ip="192.168.1.10",
        dest_ip="142.250.190.46",
        dest_port=443,
        protocol="TCP",
        src_bytes=50_000_000,     # 50MB — below 100MB threshold
        duration=120.0
    )
    res = RuleEngine.evaluate(evt)
    assert res is None
