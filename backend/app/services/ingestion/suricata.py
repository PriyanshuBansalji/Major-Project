import json
from typing import Optional, List
from app.schemas.event import NetworkEventCreate
from app.services.ingestion.normalizer import EventNormalizer


class SuricataLogParser:
    @staticmethod
    def parse_line(line: str) -> Optional[NetworkEventCreate]:
        line = line.strip()
        if not line:
            return None
        try:
            raw_event = json.loads(line)
            return EventNormalizer.normalize_suricata(raw_event)
        except json.JSONDecodeError:
            # Handle malformed lines gracefully
            return None

    @classmethod
    def parse_file(cls, filepath: str, max_records: int = 1000) -> List[NetworkEventCreate]:
        events = []
        try:
            with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                for idx, line in enumerate(f):
                    if idx >= max_records:
                        break
                    evt = cls.parse_line(line)
                    if evt:
                        events.append(evt)
        except FileNotFoundError:
            pass
        return events

