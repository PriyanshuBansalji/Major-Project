from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


class FlowPredictionRequest(BaseModel):
    proto: str = Field(default="tcp")
    service: str = Field(default="-")
    state: str = Field(default="FIN")
    dur: float = Field(default=0.0)
    sbytes: int = Field(default=0)
    dbytes: int = Field(default=0)
    spkts: int = Field(default=0)
    dpkts: int = Field(default=0)
    sload: float = Field(default=0.0)
    dload: float = Field(default=0.0)
    sttl: int = Field(default=64)
    dttl: int = Field(default=64)
    smean: float = Field(default=0.0)
    dmean: float = Field(default=0.0)
    ct_srv_src: int = Field(default=1)
    ct_state_ttl: int = Field(default=0)
    ct_src_dport_ltm: int = Field(default=1)
    ct_dst_sport_ltm: int = Field(default=1)
    ct_dst_src_ltm: int = Field(default=1)


class FlowPredictionResponse(BaseModel):
    prediction: str  # Normal, Attack, or specific category (DoS, Reconnaissance, etc.)
    is_attack: bool
    confidence: float
    feature_contributions: Optional[Dict[str, float]] = None
    warning: Optional[str] = None


class BatchPredictionSummary(BaseModel):
    total_records: int
    attack_count: int
    normal_count: int
    processing_time_ms: float
    preview_results: List[Dict[str, Any]]
    csv_download_token: str


class ModelMetricsResponse(BaseModel):
    model_name: str
    algorithm: str
    version: str
    classification_mode: Optional[str] = "binary"
    training_timestamp: str
    dataset: str
    train_split: str
    test_split: str
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    false_positive_rate: float
    confusion_matrix: Dict[str, int]
    per_class_metrics: Dict[str, Dict[str, float]]
    top_features: List[Dict[str, Any]]

