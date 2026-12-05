"""
NetSentinel AI — Random Forest Training Pipeline
Supports:
  - Binary classification: Normal vs Attack  (default)
  - Multiclass classification: 10 attack categories (--multiclass flag)

Improvements:
  - class_weight='balanced' for multiclass (handles rare classes)
  - More trees (200) for better generalization
  - Min samples leaf tuned to reduce overfitting
  - SMOTE-style oversampling for very rare classes

Dataset: UNSW-NB15
  Training: data/raw/UNSW_NB15_training-set.csv  (175,341 records)
  Testing:  data/raw/UNSW_NB15_testing-set.csv   (82,332 records)
"""

import os
import json
import argparse
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.utils import resample
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report
)
import joblib

# ── Feature schema ──────────────────────────────────────────────────────────
FEATURE_COLS = [
    "dur", "proto", "service", "state", "spkts", "dpkts",
    "sbytes", "dbytes", "sttl", "dttl", "sload", "dload",
    "smean", "dmean", "ct_srv_src", "ct_state_ttl", "ct_dst_src_ltm"
]

PROTO_MAP   = {"tcp": 1, "udp": 2, "icmp": 3, "arp": 4}
SERVICE_MAP = {"-": 0, "http": 1, "dns": 2, "ftp": 3, "smtp": 4,
               "ssh": 5, "ssl": 6, "smb": 7}
STATE_MAP   = {"FIN": 1, "CON": 2, "INT": 3, "REQ": 4, "RST": 5, "ACC": 6}

ATTACK_CAT_MAP = {
    "Normal": 0, "Generic": 1, "Exploits": 2, "Fuzzers": 3,
    "DoS": 4, "Reconnaissance": 5, "Analysis": 6,
    "Backdoor": 7, "Shellcode": 8, "Worms": 9,
}
ATTACK_CAT_NAMES = {v: k for k, v in ATTACK_CAT_MAP.items()}


# ── Preprocessing ────────────────────────────────────────────────────────────
def preprocess_df(df: pd.DataFrame) -> pd.DataFrame:
    processed = pd.DataFrame()
    for col in FEATURE_COLS:
        if col in df.columns:
            if col == "proto":
                processed[col] = df[col].astype(str).str.lower().map(PROTO_MAP).fillna(0)
            elif col == "service":
                processed[col] = df[col].astype(str).str.lower().map(SERVICE_MAP).fillna(0)
            elif col == "state":
                processed[col] = df[col].astype(str).str.upper().map(STATE_MAP).fillna(0)
            else:
                processed[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
        else:
            processed[col] = 0.0
    return processed


def get_labels(df: pd.DataFrame, multiclass: bool) -> np.ndarray:
    if multiclass:
        raw = df["attack_cat"].astype(str).str.strip()
        return raw.map(ATTACK_CAT_MAP).fillna(1).astype(int).values
    else:
        return df["label"].astype(int).values


def oversample_rare_classes(X: pd.DataFrame, y: np.ndarray,
                             min_samples: int = 500) -> tuple:
    """
    Oversample classes with fewer than min_samples using bootstrap resampling.
    This helps rare classes (Worms=130, Shellcode=1133) get better representation.
    """
    X_res, y_res = X.copy(), y.copy()
    unique, counts = np.unique(y, return_counts=True)

    for cls, cnt in zip(unique, counts):
        if cnt < min_samples:
            idx = np.where(y_res == cls)[0]
            X_cls = X_res.iloc[idx]
            y_cls = y_res[idx]
            needed = min_samples - cnt
            X_over = resample(X_cls, n_samples=needed, random_state=42)
            y_over = np.full(needed, cls)
            X_res = pd.concat([X_res, X_over], ignore_index=True)
            y_res = np.concatenate([y_res, y_over])
            print(f"       Oversampled class '{ATTACK_CAT_NAMES.get(cls, cls)}': "
                  f"{cnt} → {cnt + needed}")

    return X_res, y_res


# ── Synthetic fallback ───────────────────────────────────────────────────────
def generate_synthetic(n: int = 5000) -> pd.DataFrame:
    np.random.seed(42)
    dur     = np.random.exponential(1.5, n)
    proto   = np.random.choice([1, 2, 3], n, p=[0.75, 0.20, 0.05])
    service = np.random.choice([0, 1, 2, 5, 6], n, p=[0.3, 0.4, 0.15, 0.05, 0.1])
    state   = np.random.choice([1, 2, 3], n, p=[0.8, 0.15, 0.05])
    spkts   = np.random.randint(1, 100, n)
    dpkts   = np.random.randint(1, 120, n)
    sbytes  = spkts * np.random.randint(60, 1400, n)
    dbytes  = dpkts * np.random.randint(60, 1400, n)
    sttl    = np.random.choice([64, 128, 255], n)
    dttl    = np.random.choice([64, 128, 255], n)
    sload   = (sbytes * 8.0) / (dur + 0.001)
    dload   = (dbytes * 8.0) / (dur + 0.001)
    smean   = sbytes / spkts
    dmean   = dbytes / dpkts
    ct_srv_src    = np.random.randint(1, 10, n)
    ct_state_ttl  = np.random.choice([0, 1, 2], n, p=[0.7, 0.2, 0.1])
    ct_dst_src_ltm = np.random.randint(1, 10, n)
    labels  = np.zeros(n, dtype=int)
    attack_cat = ["Normal"] * n

    atk_idx = np.random.choice(n, int(n * 0.4), replace=False)
    for idx in atk_idx:
        t = np.random.choice(["dos", "scan", "exfil"])
        labels[idx] = 1
        if t == "dos":
            attack_cat[idx] = "DoS"
            spkts[idx] = np.random.randint(1000, 50000)
            dur[idx]   = 0.001
        elif t == "scan":
            attack_cat[idx] = "Reconnaissance"
            spkts[idx] = 1; dpkts[idx] = 0; dur[idx] = 0.0
        elif t == "exfil":
            attack_cat[idx] = "Exploits"
            sbytes[idx] = np.random.randint(10_000_000, 50_000_000)

    return pd.DataFrame({
        "dur": dur, "proto": proto, "service": service, "state": state,
        "spkts": spkts, "dpkts": dpkts, "sbytes": sbytes, "dbytes": dbytes,
        "sttl": sttl, "dttl": dttl, "sload": sload, "dload": dload,
        "smean": smean, "dmean": dmean, "ct_srv_src": ct_srv_src,
        "ct_state_ttl": ct_state_ttl, "ct_dst_src_ltm": ct_dst_src_ltm,
        "label": labels, "attack_cat": attack_cat
    })


# ── Main training function ───────────────────────────────────────────────────
def train_and_evaluate(train_csv=None, test_csv=None,
                       use_synthetic=False, multiclass=False):
    os.makedirs("./ml/artifacts", exist_ok=True)
    os.makedirs("./ml/reports", exist_ok=True)

    mode_label = "Multiclass (10 Categories)" if multiclass else "Binary (Normal vs Attack)"
    print(f"[INFO] Classification mode: {mode_label}")

    if use_synthetic or not (train_csv and os.path.exists(train_csv)):
        print("[INFO] Generating synthetic benchmark data...")
        train_full = generate_synthetic(6000)
        test_full  = generate_synthetic(2000)
        dataset_info = "Synthetic UNSW-NB15 Compliant Benchmark"
    else:
        print(f"[INFO] Loading training set: {train_csv}")
        train_full = pd.read_csv(train_csv)
        print(f"[INFO] Loading test set:     {test_csv}")
        test_full  = pd.read_csv(test_csv)
        dataset_info = "UNSW-NB15 Official Dataset"

    X_train = preprocess_df(train_full)
    y_train = get_labels(train_full, multiclass)
    X_test  = preprocess_df(test_full)
    y_test  = get_labels(test_full, multiclass)

    print(f"[INFO] Train: {len(X_train)} | Test: {len(X_test)} | Features: {len(FEATURE_COLS)}")

    if multiclass:
        unique, counts = np.unique(y_train, return_counts=True)
        for u, c in zip(unique, counts):
            print(f"       {ATTACK_CAT_NAMES.get(u, u)}: {c}")

        # Oversample rare classes to at least 500 samples
        print("[INFO] Oversampling rare classes...")
        X_train, y_train = oversample_rare_classes(X_train, y_train, min_samples=500)
        print(f"[INFO] After oversampling: {len(X_train)} training samples")

    print("[INFO] Training Random Forest (improved parameters)...")

    if multiclass:
        rf = RandomForestClassifier(
            n_estimators=200,        # More trees = better generalization
            max_depth=20,            # Deeper trees for complex multiclass
            min_samples_leaf=2,      # Avoid overfitting on rare classes
            min_samples_split=5,
            class_weight="balanced", # Key improvement — weights rare classes higher
            random_state=42,
            n_jobs=-1
        )
    else:
        rf = RandomForestClassifier(
            n_estimators=200,
            max_depth=18,
            min_samples_leaf=2,
            min_samples_split=5,
            random_state=42,
            n_jobs=-1
        )

    rf.fit(X_train, y_train)

    print("[INFO] Evaluating on held-out test set...")
    y_pred = rf.predict(X_test)

    avg  = "macro" if multiclass else "binary"
    acc  = float(accuracy_score(y_test, y_pred))
    prec = float(precision_score(y_test, y_pred, average=avg, zero_division=0))
    rec  = float(recall_score(y_test, y_pred, average=avg, zero_division=0))
    f1   = float(f1_score(y_test, y_pred, average=avg, zero_division=0))

    print(f"[RESULT] Accuracy={acc:.4f}  Precision={prec:.4f}  "
          f"Recall={rec:.4f}  F1={f1:.4f}")

    # Confusion matrix (binary only)
    if not multiclass:
        cm = confusion_matrix(y_test, y_pred)
        tn, fp, fn, tp = [int(v) for v in cm.ravel()]
        fpr    = float(fp / (fp + tn)) if (fp + tn) > 0 else 0.0
        cm_dict = {"tn": tn, "fp": fp, "fn": fn, "tp": tp}
    else:
        cm_dict = {}
        fpr = 0.0

    # Per-class metrics
    if multiclass:
        class_names = [ATTACK_CAT_NAMES.get(i, str(i))
                       for i in sorted(np.unique(y_test))]
    else:
        class_names = ["Normal", "Attack"]

    report = classification_report(
        y_test, y_pred, target_names=class_names,
        output_dict=True, zero_division=0
    )
    per_class = {}
    for cname in class_names:
        if cname in report:
            per_class[cname] = {
                "precision": round(report[cname]["precision"], 4),
                "recall":    round(report[cname]["recall"], 4),
                "f1_score":  round(report[cname]["f1-score"], 4),
                "support":   int(report[cname]["support"])
            }

    # Top features
    importances = rf.feature_importances_
    top_feats = [
        {"name": col, "importance": round(float(imp), 4)}
        for col, imp in sorted(
            zip(FEATURE_COLS, importances), key=lambda x: x[1], reverse=True
        )[:5]
    ]

    metadata = {
        "model_name":          "Random Forest Intrusion Detection Classifier",
        "algorithm":           f"RandomForestClassifier(n_estimators=200, max_depth={'20' if multiclass else '18'}, class_weight={'balanced' if multiclass else 'None'})",
        "version":             "2.0.0",
        "classification_mode": "multiclass" if multiclass else "binary",
        "training_timestamp":  datetime.now(timezone.utc).isoformat(),
        "dataset":             dataset_info,
        "train_split":         f"{len(X_train)} records (with oversampling)" if multiclass else f"{len(X_train)} records",
        "test_split":          f"{len(X_test)} records",
        "evaluation": {
            "accuracy":           round(acc, 4),
            "precision":          round(prec, 4),
            "recall":             round(rec, 4),
            "f1_score":           round(f1, 4),
            "false_positive_rate": round(fpr, 4),
            "confusion_matrix":   cm_dict,
            "per_class_metrics":  per_class
        },
        "top_features":        top_feats,
        "attack_categories":   list(ATTACK_CAT_MAP.keys()) if multiclass else ["Normal", "Attack"]
    }

    # Save artifacts
    joblib.dump(rf, "./ml/artifacts/rf_model.joblib")
    with open("./ml/artifacts/model_metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    with open("./ml/reports/evaluation_report.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    print(f"[SUCCESS] Model saved → ./ml/artifacts/rf_model.joblib")
    print(f"[SUCCESS] Version: 2.0.0 | Mode: {mode_label}")
    return metadata


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--train-csv",  default="data/raw/UNSW_NB15_training-set.csv")
    parser.add_argument("--test-csv",   default="data/raw/UNSW_NB15_testing-set.csv")
    parser.add_argument("--synthetic",  action="store_true")
    parser.add_argument("--multiclass", action="store_true")
    args = parser.parse_args()

    use_syn = args.synthetic
    if not os.path.exists(args.train_csv) or not os.path.exists(args.test_csv):
        print("[NOTICE] Dataset not found — using synthetic benchmark.")
        use_syn = True

    train_and_evaluate(args.train_csv, args.test_csv, use_syn, args.multiclass)
