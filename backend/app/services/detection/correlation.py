import uuid
from datetime import datetime, timezone
from typing import Optional, Tuple, Dict, Any
from sqlalchemy.orm import Session
from app.models.event import NetworkEvent
from app.models.alert import Alert
from app.schemas.event import NetworkEventCreate
from app.services.detection.rules import RuleEngine
from app.services.ml.model import MLDetector
from app.services.ml.feature_mapper import FeatureCompatibilityLayer


class AlertCorrelationEngine:
    @classmethod
    def process_event(cls, db: Session, event_data: NetworkEventCreate) -> Tuple[NetworkEvent, Optional[Alert]]:
        # 1. Deduplication Check
        existing_event = db.query(NetworkEvent).filter(NetworkEvent.dedup_hash == event_data.dedup_hash).first()
        if existing_event:
            return existing_event, None

        # 2. Evaluate Rule Engine
        rule_findings = RuleEngine.evaluate(event_data)

        # 3. Evaluate ML Prediction
        ml_detector = MLDetector.get_instance()
        flow_df, ml_warning = FeatureCompatibilityLayer.extract_from_event(event_data)

        ml_label = None
        ml_confidence = None
        ml_evidence = None

        if flow_df is not None and ml_detector.is_ready():
            try:
                pred_label, is_attack, conf, contribs, warn = ml_detector.predict_flow(
                    flow_df.iloc[0].to_dict()
                )
                ml_label = pred_label
                ml_confidence = conf
                ml_evidence = {
                    "prediction": pred_label,
                    "confidence": conf,
                    "top_contributions": contribs,
                    "warning": warn
                }
            except Exception as e:
                ml_evidence = {"prediction": "Unavailable", "confidence": 0.0, "warning": str(e)}
        elif ml_warning:
            ml_evidence = {"prediction": "Unavailable", "confidence": 0.0, "warning": ml_warning}

        # 4. Determine Combined Alert Severity & Category
        should_alert = False
        alert_title = ""
        category = "Generic"
        severity = "info"
        sig_evidence = None

        # Suricata Signature Evidence
        if event_data.signature_id or event_data.signature_name:
            should_alert = True
            alert_title = event_data.signature_name or f"Signature {event_data.signature_id}"
            severity = event_data.severity
            category = event_data.raw_payload.get("alert", {}).get("category", "Signature Alert") if event_data.raw_payload else "Signature Alert"
            sig_evidence = {
                "signature_id": event_data.signature_id,
                "signature_name": event_data.signature_name,
                "suricata_severity": event_data.severity
            }

        # Rule Engine Evidence
        if rule_findings:
            should_alert = True
            if not alert_title:
                highest_finding = rule_findings["findings"][0]
                alert_title = highest_finding["rule_name"]
                category = highest_finding["category"]
            severity = cls._max_severity(severity, rule_findings["highest_severity"])

        # ML Detection Evidence — only alert on high confidence predictions
        if ml_label and ml_label not in ("Normal", "Unavailable") and (ml_confidence or 0) > 0.75:
            should_alert = True
            if not alert_title:
                alert_title = f"ML Detected: {ml_label} ({(ml_confidence or 0) * 100:.1f}% confidence)"
                category = f"ML Detected — {ml_label}"
            severity = cls._max_severity(severity, "high" if (ml_confidence or 0) > 0.90 else "medium")

        # 5. Persist NetworkEvent
        db_event = NetworkEvent(
            event_id=event_data.event_id,
            timestamp=event_data.timestamp,
            sensor=event_data.sensor,
            src_ip=event_data.src_ip,
            src_port=event_data.src_port,
            dest_ip=event_data.dest_ip,
            dest_port=event_data.dest_port,
            protocol=event_data.protocol,
            service=event_data.service,
            duration=event_data.duration,
            src_bytes=event_data.src_bytes,
            dest_bytes=event_data.dest_bytes,
            src_pkts=event_data.src_pkts,
            dest_pkts=event_data.dest_pkts,
            conn_state=event_data.conn_state,
            is_suspicious=1 if should_alert else (1 if (ml_label and ml_label not in ("Normal", "Unavailable")) else 0),
            ml_predicted_label=ml_label,
            ml_confidence=ml_confidence,
            signature_id=event_data.signature_id,
            signature_name=event_data.signature_name,
            severity=severity,
            raw_payload=event_data.raw_payload,
            dedup_hash=event_data.dedup_hash
        )
        db.add(db_event)

        # 6. Persist Alert if triggered
        db_alert = None
        if should_alert:
            alert_id = f"alt-{uuid.uuid4().hex[:12]}"
            db_alert = Alert(
                alert_id=alert_id,
                event_id=event_data.event_id,
                title=alert_title,
                category=category,
                severity=severity,
                status="New",
                src_ip=event_data.src_ip,
                dest_ip=event_data.dest_ip,
                src_port=event_data.src_port,
                dest_port=event_data.dest_port,
                protocol=event_data.protocol,
                signature_evidence=sig_evidence,
                rule_evidence=rule_findings,
                ml_evidence=ml_evidence
            )
            db.add(db_alert)

        db.commit()
        db.refresh(db_event)
        if db_alert:
            db.refresh(db_alert)

        return db_event, db_alert

    @staticmethod
    def _max_severity(s1: str, s2: str) -> str:
        ranks = {"info": 0, "low": 1, "medium": 2, "high": 3, "critical": 4}
        r1 = ranks.get(s1.lower(), 0)
        r2 = ranks.get(s2.lower(), 0)
        return s1 if r1 >= r2 else s2

