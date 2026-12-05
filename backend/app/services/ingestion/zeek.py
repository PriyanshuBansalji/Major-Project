import json
from typing import Optional, List
from app.schemas.event import NetworkEventCreate
from app.services.ingestion.normalizer import EventNormalizer


class ZeekLogParser:
    @staticmethod
    def parse_line(line: str) -> Optional[NetworkEventCreate]:
        line = line.strip()
        # Skip header/comment lines in Zeek logs
        if not line or line.startswith("#"):
            return None
        try:
            raw_event = json.loads(line)
            return EventNormalizer.normalize_zeek(raw_event)
        except json.JSONDecodeError:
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

