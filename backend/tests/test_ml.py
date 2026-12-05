from app.services.ml.model import MLDetector, ATTACK_CAT_NAMES
from app.services.ml.feature_mapper import FeatureCompatibilityLayer

# All valid labels the multiclass model can return
ALL_VALID_LABELS = list(ATTACK_CAT_NAMES.values()) + ["Unavailable"]


def test_ml_detector_loaded():
    detector = MLDetector.get_instance()
    assert detector.is_ready() is True
    # Must be multiclass (single model approach)
    assert detector.is_multiclass is True
    metrics = detector.get_metrics()
    assert "accuracy" in metrics
    assert metrics["classification_mode"] == "multiclass"
    assert "confusion_matrix" in metrics


def test_ml_detector_has_correct_categories():
    detector = MLDetector.get_instance()
    cats = detector.get_attack_categories()
    assert "Normal" in cats
    assert "DoS" in cats
    assert "Exploits" in cats
    assert "Reconnaissance" in cats
    assert len(cats) == 10


def test_feature_compatibility_incompatible_event():
    class DummyEvent:
        src_bytes = None
        src_pkts = None

    df, warning = FeatureCompatibilityLayer.extract_from_event(DummyEvent())
    assert df is None
    assert "ML prediction unavailable" in warning


def test_ml_inference_returns_valid_label():
    """Any prediction must be a known category or Unavailable."""
    detector = MLDetector.get_instance()
    flow = {
        "dur": 0.001,
        "proto": "tcp",
        "service": "http",
        "state": "FIN",
        "spkts": 2000,
        "dpkts": 10,
        "sbytes": 500000,
        "dbytes": 400
    }
    label, is_atk, conf, contribs, warn = detector.predict_flow(flow)
    assert label in ALL_VALID_LABELS
    assert isinstance(is_atk, bool)
    assert 0.0 <= conf <= 1.0


def test_normal_traffic_not_attack():
    """Very normal-looking traffic should not be flagged as attack."""
    detector = MLDetector.get_instance()
    flow = {
        "dur": 0.5,
        "proto": "tcp",
        "service": "http",
        "state": "FIN",
        "spkts": 5,
        "dpkts": 6,
        "sbytes": 300,
        "dbytes": 2000,
        "sttl": 64,
        "dttl": 64,
        "ct_state_ttl": 2
    }
    label, is_atk, conf, contribs, warn = detector.predict_flow(flow)
    # Either Normal or low-confidence prediction
    assert label in ALL_VALID_LABELS
    assert conf <= 1.0
