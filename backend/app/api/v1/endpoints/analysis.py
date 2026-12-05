import io
import uuid
import time
from typing import Dict, Any
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import Response
from cachetools import TTLCache
import pandas as pd
from app.schemas.ml import FlowPredictionRequest, FlowPredictionResponse, BatchPredictionSummary
from app.services.ml.model import MLDetector
from app.services.ml.feature_mapper import FeatureCompatibilityLayer

router = APIRouter()

# TTL cache: max 50 exports, each expires after 15 minutes
EXPORT_CACHE: TTLCache = TTLCache(maxsize=50, ttl=900)


@router.post("/analysis", response_model=FlowPredictionResponse)
def analyze_single_flow(flow: FlowPredictionRequest):
    detector = MLDetector.get_instance()
    pred_label, is_attack, conf, contribs, warning = detector.predict_flow(flow.model_dump())
    return FlowPredictionResponse(
        prediction=pred_label,
        is_attack=is_attack,
        confidence=conf,
        feature_contributions=contribs,
        warning=warning
    )


@router.post("/analysis/csv", response_model=BatchPredictionSummary)
async def analyze_csv_batch(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")

    content = await file.read()
    if len(content) > 25 * 1024 * 1024:  # 25 MB limit
        raise HTTPException(status_code=400, detail="CSV file exceeds maximum limit of 25MB")

    try:
        df = pd.read_csv(io.BytesIO(content))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Malformed CSV: {str(e)}")

    if len(df) == 0:
        raise HTTPException(status_code=400, detail="CSV file is empty")

    # Protection against label leakage: drop label/attack_cat if uploaded
    for leak_col in ["label", "attack_cat", "is_attack", "is_suspicious"]:
        if leak_col in df.columns:
            df = df.drop(columns=[leak_col])

    start_time = time.time()
    detector = MLDetector.get_instance()

    # Limit batch to first 5000 rows
    max_rows = min(5000, len(df))
    df_batch = df.iloc[:max_rows].copy()

    # Vectorized batch prediction — much faster than row-by-row loop
    predictions = []
    confidences = []
    attack_count = 0

    try:
        from app.services.ml.feature_mapper import FeatureCompatibilityLayer
        import numpy as np

        # Build feature matrix for all rows at once
        all_features = []
        valid_indices = []

        for i in range(max_rows):
            row_dict = df_batch.iloc[i].to_dict()
            feat_df, warning = FeatureCompatibilityLayer.extract_from_dict(row_dict)
            if feat_df is not None:
                all_features.append(feat_df.values[0])
                valid_indices.append(i)

        if all_features and detector.is_ready():
            import numpy as np
            X = np.array(all_features)
            probs_all = detector.model.predict_proba(X)

            if detector.is_multiclass:
                pred_indices = np.argmax(probs_all, axis=1)
                from app.services.ml.model import ATTACK_CAT_NAMES
                pred_labels = [ATTACK_CAT_NAMES.get(int(idx), "Generic") for idx in pred_indices]
                pred_confs  = [round(float(probs_all[i][pred_indices[i]]), 4) for i in range(len(pred_indices))]
            else:
                attack_probs = probs_all[:, 1]
                pred_labels  = ["Attack" if p >= 0.5 else "Normal" for p in attack_probs]
                pred_confs   = [round(float(p if p >= 0.5 else 1 - p), 4) for p in attack_probs]

            # Map back to all rows
            label_map = {vi: (pred_labels[i], pred_confs[i]) for i, vi in enumerate(valid_indices)}
            for i in range(max_rows):
                if i in label_map:
                    lbl, conf = label_map[i]
                else:
                    lbl, conf = "Unavailable", 0.0
                predictions.append(lbl)
                confidences.append(conf)
                if lbl not in ("Normal", "Unavailable"):
                    attack_count += 1
        else:
            # Fallback row by row
            for i in range(max_rows):
                pred, is_atk, conf, _, _ = detector.predict_flow(df_batch.iloc[i].to_dict())
                predictions.append(pred)
                confidences.append(conf)
                if is_atk:
                    attack_count += 1

    except Exception as e:
        # Safe fallback
        for i in range(max_rows):
            pred, is_atk, conf, _, _ = detector.predict_flow(df_batch.iloc[i].to_dict())
            predictions.append(pred)
            confidences.append(conf)
            if is_atk:
                attack_count += 1

    df_out = df_batch.copy()
    df_out["predicted_label"]   = predictions
    df_out["model_confidence"]  = confidences

    # Generate CSV token for download
    csv_str = df_out.to_csv(index=False)
    token = f"export-{uuid.uuid4().hex[:12]}"
    EXPORT_CACHE[token] = csv_str

    preview_rows = df_out.head(10).to_dict(orient="records")

    return BatchPredictionSummary(
        total_records=max_rows,
        attack_count=attack_count,
        normal_count=max_rows - attack_count,
        processing_time_ms=round((time.time() - start_time) * 1000, 2),
        preview_results=preview_rows,
        csv_download_token=token
    )


@router.get("/analysis/export/{token}")
def export_batch_results(token: str):
    if token not in EXPORT_CACHE:
        raise HTTPException(status_code=404, detail="Export record expired or not found")
    csv_data = EXPORT_CACHE[token]
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=netsentinel_predictions_{token}.csv"}
    )

