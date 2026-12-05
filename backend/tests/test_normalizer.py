from app.services.ingestion.normalizer import EventNormalizer
from app.services.ingestion.suricata import SuricataLogParser
from app.services.ingestion.zeek import ZeekLogParser


def test_suricata_eve_normalization():
    line = '{"timestamp":"2026-10-29T10:15:32.124500+0000","event_type":"alert","src_ip":"192.168.1.105","src_port":54321,"dest_ip":"10.0.0.15","dest_port":80,"proto":"TCP","alert":{"signature_id":2010935,"signature":"ET SCAN Potential Nmap SYN Stealth Scan","category":"Attempted Information Leak","severity":2}}'
    evt = SuricataLogParser.parse_line(line)
    assert evt is not None
    assert evt.src_ip == "192.168.1.105"
    assert evt.sensor == "suricata"
    assert evt.severity == "high"   # severity=2 → high
    assert evt.is_suspicious == 1


def test_suricata_severity1_maps_to_critical():
    """Suricata severity=1 (most severe) → critical."""
    line = '{"timestamp":"2026-10-29T10:00:00+0000","event_type":"alert","src_ip":"10.0.0.1","src_port":1234,"dest_ip":"10.0.0.2","dest_port":445,"proto":"TCP","alert":{"signature_id":999,"signature":"Test Critical","category":"Exploit","severity":1}}'
    evt = SuricataLogParser.parse_line(line)
    assert evt is not None
    assert evt.severity == "critical"


def test_zeek_json_normalization():
    line = '{"ts":1793268932.124,"uid":"C9k28a1lP9w38","id.orig_h":"192.168.1.105","id.orig_p":54321,"id.resp_h":"10.0.0.15","id.resp_p":80,"proto":"tcp","service":"http","duration":0.045,"orig_bytes":145,"resp_bytes":890,"conn_state":"SF","orig_pkts":5,"resp_pkts":6}'
    evt = ZeekLogParser.parse_line(line)
    assert evt is not None
    assert evt.src_ip == "192.168.1.105"
    assert evt.dest_port == 80
    assert evt.protocol == "TCP"
    assert evt.src_bytes == 145
    assert evt.dest_bytes == 890
    assert evt.sensor == "zeek"


def test_dedup_hash_stability():
    h1 = EventNormalizer.compute_dedup_hash("suricata", "2026-10-29T10:00:00", "1.1.1.1", 1234, "2.2.2.2", 80, "TCP", "uid1")
    h2 = EventNormalizer.compute_dedup_hash("suricata", "2026-10-29T10:00:00", "1.1.1.1", 1234, "2.2.2.2", 80, "TCP", "uid1")
    h3 = EventNormalizer.compute_dedup_hash("suricata", "2026-10-29T10:00:01", "1.1.1.1", 1234, "2.2.2.2", 80, "TCP", "uid1")
    assert h1 == h2
    assert h1 != h3

