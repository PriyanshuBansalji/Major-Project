from fastapi import APIRouter
from app.schemas.ml import ModelMetricsResponse
from app.services.ml.model import MLDetector

router = APIRouter()


@router.get("/models")
def get_models_info():
    detector = MLDetector.get_instance()
    return {
        "active_model": "Random Forest Intrusion Detector",
        "framework": "scikit-learn",
        "status": "ready" if detector.is_ready() else "degraded",
        "classification_mode": detector.metadata.get("classification_mode", "binary"),
        "dataset_baseline": "UNSW-NB15",
        "features_count": 17,
        "classification_type": "Multiclass (10 categories)" if detector.is_multiclass else "Binary (Normal vs Attack)",
        "attack_categories": detector.get_attack_categories()
    }


@router.get("/models/metrics", response_model=ModelMetricsResponse)
def get_model_metrics():
    detector = MLDetector.get_instance()
    return detector.get_metrics()

