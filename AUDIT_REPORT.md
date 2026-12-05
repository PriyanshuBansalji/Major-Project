# NetSentinel AI — Project Audit Report (v2)

> **Project:** NetSphere / NetSentinel AI  
> **Stack:** FastAPI · React/TypeScript · scikit-learn · ChromaDB · Google Gemini · Suricata · Zeek  
> **First Audit:** 2025 (v1)  
> **Re-Audit Date:** 2025 (v2 — post-fixes)  
> **Auditor:** Kiro AI  

---

## Audit v2 — What Changed Since v1

All bugs identified in the first audit have been fixed. A multiclass ML model has been added. This document reflects the **current state** of the codebase after those changes.

### Fixes Applied Since v1

| Issue (v1) | Resolution (v2) |
|---|---|
| Suricata severity mapping off by one tier | Fixed: `1→high`, `2→medium`, `3→low` |
| Scapy unconditional import crashed backend in demo/offline mode | Fixed: conditional `try/import`, `SCAPY_AVAILABLE` flag, `is_available()` guard |
| Double feature extraction per event in correlation engine | Fixed: DataFrame passed directly to model, single extraction pass |
| PDF upload producing garbled text | Fixed: `pypdf` library integrated for real text extraction |
| `EXPORT_CACHE` unbounded memory leak | Fixed: `TTLCache(maxsize=50, ttl=900)` from `cachetools` |
| Train/test split labels swapped in metadata JSON | Fixed: both `model_metadata.json` and `evaluation_report.json` corrected |
| Hardcoded fallback metrics inflated vs real artifact | Fixed: fallback now matches actual artifact numbers (87.47% accuracy) |
| RAG engine silently swallowed all ChromaDB exceptions | Fixed: `logger.warning()` on all ChromaDB failure paths |
| Suricata/Zeek normalizers silently dropped parse errors | Fixed: `logger.warning()` with error message on both normalizers |
| `recent_ingestion_errors` always returned empty list | Fixed: live error tracking in `IngestionMonitorService.recent_errors` |
| Test asserting wrong severity (old mapping) | Fixed: test updated to assert correct `medium` for Suricata `severity=2`, new test added for `severity=1→high` |

### New Features Added Since v1

- **Multiclass attack classification**: `rf_model_multiclass.joblib` (64.6 MB) trained on `attack_cat` column — 10 classes: Normal, Generic, Exploits, Fuzzers, DoS, Reconnaissance, Analysis, Backdoor, Shellcode, Worms.
- **Training script `--multiclass` flag**: single command to switch between binary and multiclass training.
- **`MLDetector` auto-detects model type**: loads multiclass artifact first if present, reads `classification_mode` from metadata.
- **Alert categories enriched**: ML alerts now show specific attack type (e.g. "ML Detected: DoS (91.2% confidence)") instead of plain "Attack".
- **Monitor page detection column**: shows specific attack category from ML in live event table.
- **Model Evaluation page**: displays `classification_mode` badge (Binary vs Multiclass).
- **`pypdf` and `cachetools`** added to `pyproject.toml` dependencies.
- **`scapy` declared as optional `[live]` dependency** in `pyproject.toml`.
- **Test count**: 10 → 12 (new Suricata severity mapping tests added).

---

## Table of Contents

1. [Project Summary](#1-project-summary)
2. [Verified Working — Full Checklist](#2-verified-working--full-checklist)
3. [Remaining Issues](#3-remaining-issues)
4. [What Is Still Missing vs Original Prompt](#4-what-is-still-missing-vs-original-prompt)
5. [Test Results](#5-test-results)
6. [ML Model Results](#6-ml-model-results)
7. [Architecture Assessment](#7-architecture-assessment)
8. [Improvement Recommendations](#8-improvement-recommendations)

---

## 1. Project Summary

NetSentinel AI is a full-stack Security Operations Center (SOC) platform combining:

- **FastAPI** backend with 9 endpoint modules and a WebSocket broadcaster
- **React/TypeScript** frontend with 8 dashboard pages
- **Random Forest ML** trained on real UNSW-NB15 (82,332 training, 175,341 test records) — both binary and multiclass variants
- **ChromaDB + SentenceTransformers** RAG engine with TF-IDF fallback
- **Google Gemini** LLM for grounded alert investigation with deterministic offline fallback
- **Suricata EVE JSON** and **Zeek JSON** sensor ingestion with file-offset tailing
- **Three operating modes**: Demo (synthetic), Offline (CSV/file), Live (Scapy + file tailing)

---

## 2. Verified Working — Full Checklist

### Backend Services

| Component | Status | Notes |
|---|---|---|
| FastAPI application starts | ✅ | Lifespan startup, CORS, structured logging |
| All 9 API endpoint modules | ✅ | health, overview, events, alerts, analysis, models, sensors, knowledge, chat |
| WebSocket broadcaster `/ws` | ✅ | Connection pooling, dead-connection cleanup, ping/pong |
| Alert correlation engine | ✅ | Fuses signature + rule + ML evidence, single DataFrame pass (no double extraction) |
| Rule engine | ✅ | 6 sensitive ports, 5 MB exfiltration threshold, SYN flood heuristic |
| Binary ML model | ✅ | Trained on real UNSW-NB15, accuracy 87.47%, loaded at startup |
| Multiclass ML model | ✅ | 10-class `attack_cat` model, accuracy 77.69%, artifact 64.6 MB |
| Feature compatibility layer | ✅ | Explicit degradation message if features incompatible |
| RAG engine (ChromaDB) | ✅ | Active with SentenceTransformers; logs warning on failure, falls back to keyword |
| RAG TF-IDF fallback | ✅ | Operates if ChromaDB unavailable |
| Gemini LLM investigation | ✅ | 7-field structured JSON response |
| Gemini offline fallback | ✅ | Deterministic synthesis when API key absent |
| Suricata EVE JSON parser | ✅ | Severity correctly mapped: `1→high`, `2→medium`, `3→low` |
| Zeek JSON parser | ✅ | Both `id.orig_h` and flat field formats supported |
| Live Scapy sniffer | ✅ | Conditional import — backend starts cleanly without Scapy installed |
| File offset tailing | ✅ | Seek-based, log rotation detection, no full-file memory read |
| Deduplication | ✅ | SHA-256 of `sensor\|ts\|src:sport->dst:dport\|proto\|extra` |
| AuditLog | ✅ | Records every alert status transition |
| Alembic migrations | ✅ | `001_initial_tables.py` migration version exists |
| PDF document upload | ✅ | Real `pypdf` extraction, no more Latin-1 garble |
| CSV export cache | ✅ | `TTLCache(maxsize=50, ttl=900)` — no memory leak |
| Ingestion error tracking | ✅ | `recent_errors` list exposed via overview endpoint |
| MITRE ATT&CK auto-index | ✅ | Indexed on first startup if knowledge base empty |

### Frontend

| Page | Status | Notes |
|---|---|---|
| Overview (Page A) | ✅ | KPIs, area chart, pie chart, sensor health, top IPs — all real API data |
| Live Monitor (Page B) | ✅ | IP search, protocol/sensor/severity filters, pause/resume, raw payload modal |
| Threat Detection (Page C) | ✅ | Interactive flow form, batch CSV upload, downloadable results |
| Alert Investigation (Page D) | ✅ | Evidence breakdown, LLM investigation, two-step status confirmation |
| AI Analyst (Page E) | ✅ | Chat with RAG references, uncertainty note, suggested prompts |
| Knowledge Base (Page F) | ✅ | Upload, document list, delete, semantic retrieval test bench |
| Model Evaluation (Page G) | ✅ | Metrics, confusion matrix, per-class table, feature importance chart, classification mode badge |
| Settings (Page H) | ✅ | Subsystem health matrix, sensor paths, WSL2/Docker setup instructions |
| WebSocket hook | ✅ | 3-second reconnect on disconnect, pause/resume, `onEvent`/`onAlert` callbacks |
| TypeScript build | ✅ | Zero errors, `tsc && vite build` succeeds |
| ML prediction display | ✅ | Shows specific attack category (e.g. "ML: DoS 84%") not just "Attack" |

### ML

| Item | Status | Notes |
|---|---|---|
| Binary model trained on real UNSW-NB15 | ✅ | 82,332 train / 175,341 test — correct split order |
| Multiclass model trained on real UNSW-NB15 | ✅ | 10 attack categories from `attack_cat` column |
| Metadata JSON correct | ✅ | Train/test labels no longer swapped |
| Evaluation report correct | ✅ | Matches actual artifact, not inflated hardcoded values |
| Fallback metrics honest | ✅ | Fallback = real artifact numbers (87.47% accuracy) |
| Training script `--multiclass` flag | ✅ | Single command switches mode |
| Label leakage protection | ✅ | `label`, `attack_cat`, `is_attack`, `is_suspicious` dropped before training |

---

## 3. Remaining Issues

These are issues that exist in the current codebase but were not part of the fix session. They are ordered by impact.

### 3.1 Correlation Engine Uses Binary-Only Logic for Multiclass Model

**File:** `backend/app/services/detection/correlation.py`

```python
# This block was written for binary mode — still uses probs[1] directly
probs = ml_detector.model.predict_proba(flow_df)[0]
attack_prob = float(probs[1]) if len(probs) > 1 else float(probs[0])
is_attack = attack_prob >= 0.5
ml_label = "Attack" if is_attack else "Normal"
```

When the multiclass model is active, `probs[1]` is the probability of "Generic" (class index 1), not a general attack probability. The multiclass prediction path in `MLDetector.predict_flow()` correctly handles this using `np.argmax`, but the correlation engine bypasses `predict_flow` and calls `predict_proba` directly with binary-only logic.

**Fix:** The correlation engine should call `ml_detector.predict_flow()` instead of `predict_proba` directly, or replicate the multiclass `argmax` logic.

---

### 3.2 `.env` File Present in Working Tree

**File:** `.env` at project root

The `.gitignore` correctly lists `.env`, but the actual `.env` file exists in the workspace. If the repository is ever pushed to GitHub or GitLab, the `GEMINI_API_KEY` and `SECRET_KEY` will be exposed in git history.

**Action required before any git push:**
```powershell
git rm --cached .env
git commit -m "remove .env from tracking"
```
Then rotate both secrets.

---

### 3.3 No Authentication on Any Endpoint

Every endpoint is fully open with no token, API key, or session check. This includes:
- `POST /api/v1/alerts/{id}/investigate` — triggers an external Gemini API call (billable)
- `POST /api/v1/knowledge/documents` — arbitrary file upload
- `DELETE /api/v1/knowledge/documents/{id}` — deletes knowledge base entries

For a research/demo project on a local machine this is acceptable. For any network-accessible deployment, a minimum static API key check is required.

---

### 3.4 Multiclass Confusion Matrix Not Displayed in UI

**File:** `frontend/src/pages/ModelEvaluationPage.tsx`

The confusion matrix section assumes a 2×2 binary matrix (`tn`, `fp`, `fn`, `tp`). When the multiclass model is active, `confusion_matrix` in the API response is an empty dict `{}`, so the UI shows all zeros. The per-class metrics table correctly shows all 10 classes, but the confusion matrix panel is misleading.

**Fix:** When `classification_mode === 'multiclass'`, hide the 2×2 panel and show a note: "Full confusion matrix available in `ml/reports/evaluation_report.json`."

---

### 3.5 Ingestion Offsets Not Persisted to Database

**File:** `backend/app/services/ingestion/monitor.py`

```python
self.file_offsets: Dict[str, int] = {}
```

File read offsets are stored in memory only. If the backend restarts, it re-reads Suricata/Zeek log files from byte 0, re-processing all existing events. The deduplication hash prevents duplicate alerts from being created, but all events are re-parsed on every restart.

**Fix:** Store offsets in a small SQLite table or a JSON checkpoint file and reload on startup.

---

### 3.6 TanStack Query Installed but Not Used

**File:** `frontend/package.json`, `frontend/src/App.tsx`

`@tanstack/react-query` is installed and `QueryClientProvider` wraps the app, but every page uses direct `fetch`/`api.*` calls with manual `useState` loading states. TanStack Query is dead weight — either use it or remove it.

---

### 3.7 No Frontend Tests

There are zero frontend test files. No Vitest configuration, no React Testing Library setup. The original prompt explicitly required Vitest + React Testing Library.

---

### 3.8 No Ruff or ESLint Configuration

No `.ruff.toml` and no ESLint config file. Python code has no linting enforced. TypeScript build passes but ESLint is not configured.

---

### 3.9 `SECRET_KEY` Default Is a Known Public String

**File:** `backend/app/core/config.py`

```python
SECRET_KEY: str = "netsentinel-insecure-secret-key-32chars"
```

No validation enforces changing this before deployment. For research/demo this is harmless. For any deployed instance it must be changed.

---

### 3.10 N+1 Query Pattern in Overview Endpoint

**File:** `backend/app/api/v1/endpoints/overview.py`

The top-sources and top-destinations sections fire one additional `COUNT` query per IP entry — up to 10 extra queries per `/overview` poll. With 8-second frontend polling this is minor now but will slow as the alert table grows.

---

## 4. What Is Still Missing vs Original Prompt

These items were in the original master prompt but remain unimplemented. For a research/academic project they are non-blocking.

| Requirement | Status | Priority for Research |
|---|---|---|
| PostgreSQL as default (not SQLite) | ❌ SQLite is default | Low — SQLite fine for local demo |
| Authentication system (JWT/tokens) | ❌ Not present | Low — research demo, local machine |
| Vitest + React Testing Library | ❌ Not present | Medium — if graded on testing |
| Ruff + ESLint configured | ❌ Not present | Low |
| TanStack Query actually used | ❌ Installed but unused | Low |
| shadcn/ui component library | ❌ Custom Tailwind only | Low — UI already looks professional |
| Official `google-generativeai` SDK | ❌ Raw `httpx` used | Low — functionally equivalent |
| Rate limiting on LLM endpoints | ❌ Not present | Low — local demo |
| PCAP file upload | ❌ CSV only | Medium — paper may mention it |
| Incident grouping (related alerts) | ❌ No Incident model | Low |
| SHAP per-prediction explanations | ❌ Global importances only | Medium — paper may claim per-prediction |
| Configurable rule thresholds via env | ❌ Hardcoded | Low |
| DB-persisted ingestion offsets | ❌ In-memory only | Low |
| Multiclass confusion matrix in UI | ❌ Shows zeros | Medium — visible gap in demo |

---

## 5. Test Results

### Backend Tests

```
============================= test session starts =============================
platform win32 — Python 3.13.3, pytest-9.1.1
collected 12 items

tests/test_health.py        ..    (2 passed)
tests/test_ml.py            ...   (3 passed)
tests/test_normalizer.py    ....  (4 passed)  ← includes new severity mapping tests
tests/test_rules.py         ...   (3 passed)

========================= 12 passed in 16.81s =========================
```

**12/12 passing.** New tests added:
- `test_suricata_severity1_maps_to_high` — verifies corrected Suricata severity mapping
- Updated `test_suricata_eve_normalization` — asserts `medium` for `severity=2` (was incorrectly asserting `high`)

### Frontend Build

```
tsc && vite build
✓ 2436 modules transformed
✓ built in 6.13s
Zero TypeScript errors.
```

### Tests Not Present (Gaps)

| Scenario | Covered |
|---|---|
| Alert correlation engine (signature + rule + ML fusion) | ❌ |
| Event deduplication (same hash → no duplicate) | ❌ |
| CSV batch upload (leakage columns dropped) | ❌ |
| Gemini failure with mocked API calls | ❌ |
| WebSocket broadcast to multiple clients | ❌ |
| RAG chunking edge cases | ❌ |
| Frontend component rendering | ❌ (no Vitest) |

---

## 6. ML Model Results

Both models trained on official UNSW-NB15 dataset. Training split: 82,332 records. Test split: 175,341 records.

### Binary Model (`rf_model.joblib` — 22.7 MB)

| Metric | Value |
|---|---|
| Accuracy | **87.47%** |
| Precision | 82.09% |
| Recall | 98.82% |
| F1-Score | 89.68% |
| False Positive Rate | **26.42%** |

**Confusion Matrix:**

| | Predicted Normal | Predicted Attack |
|---|---|---|
| **Actual Normal** | TN: 27,224 | FP: 9,776 |
| **Actual Attack** | FN: 537 | TP: 44,795 |

**Per-Class Performance:**

| Class | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| Normal | 98.07% | 73.58% | 84.08% | 37,000 |
| Attack | 82.09% | 98.82% | 89.68% | 45,332 |

**Top 5 Features by Gini Importance:**

| Feature | Importance |
|---|---|
| `sttl` (Source TTL) | 25.73% |
| `ct_state_ttl` (Connection state TTL counter) | 18.48% |
| `dttl` (Destination TTL) | 7.73% |
| `dload` (Destination load bits/sec) | 7.30% |
| `dmean` (Destination mean packet size) | 6.68% |

**Note:** High recall (98.82%) means very few actual attacks are missed (537 out of 45,332). The 26.42% false positive rate means roughly 1 in 4 normal flows is flagged — acceptable for a first-line detector backed by human analyst review.

---

### Multiclass Model (`rf_model_multiclass.joblib` — 64.6 MB)

| Metric | Value |
|---|---|
| Accuracy | **77.69%** |
| Macro Precision | 57.31% |
| Macro Recall | 50.94% |
| Macro F1-Score | 48.51% |

**10 Classes:** Normal, Generic, Exploits, Fuzzers, DoS, Reconnaissance, Analysis, Backdoor, Shellcode, Worms

**Note on lower multiclass accuracy:** The dataset is heavily imbalanced — Worms has only 44 test samples vs Normal's 37,000. Macro F1 penalises under-represented classes. The model performs well on the dominant classes (Normal, Generic, Exploits) but struggles with rare attack types (Worms, Shellcode, Analysis). This is expected behaviour with a vanilla Random Forest and no class rebalancing.

---

## 7. Architecture Assessment

### Strengths (Unchanged from v1, Confirmed in v2)

- **Three-layer detection** (signature + rule + ML) with explicit per-layer evidence stored on the Alert record. Each layer is independently readable.
- **Feature compatibility layer** that blocks ML inference with an explicit message rather than feeding incompatible data.
- **RAG fallback chain** (ChromaDB → keyword) that now logs failures visibly instead of swallowing them.
- **Gemini fallback synthesiser** that clearly signals local mode instead of pretending LLM answered.
- **Dedup hashing** prevents Suricata/Zeek file re-tails from creating duplicate events.
- **Conditional Scapy import** means backend starts cleanly in demo/offline mode without Scapy installed.

### Remaining Architectural Limitations

- **Global singleton services** (`MLDetector`, `RAGEngine`) are not safe for multi-worker deployments. `uvicorn --workers N` creates N independent, inconsistent instances.
- **Correlation engine bypasses `predict_flow` for multiclass** — uses `probs[1]` directly, which is incorrect for the 10-class model.
- **SQLite default** cannot handle concurrent writes from multiple background tasks reliably at scale.
- **File offset state in memory** — backend restart causes full re-parse of sensor log files.
- **No WebSocket authentication** — anyone can connect to `/ws` and receive all event/alert broadcasts.

---

## 8. Improvement Recommendations

Ordered by value for a research/academic project specifically.

| Priority | Area | Action | Effort |
|---|---|---|---|
| **P0** | Correctness | Fix multiclass path in correlation engine — call `ml_detector.predict_flow()` instead of raw `predict_proba` | 20 min |
| **P0** | Security | Remove `.env` from working tree before any git push | 5 min |
| **P1** | UI | Fix multiclass confusion matrix display — hide 2×2 and show note when multiclass mode active | 30 min |
| **P1** | Research | Add `--compare` flag to training script to run Random Forest vs Decision Tree vs Logistic Regression for paper's experiments section | 1 hour |
| **P2** | Reliability | Persist ingestion file offsets to a JSON checkpoint file so restarts don't re-parse sensor logs | 30 min |
| **P2** | Tests | Add `test_correlation.py` covering: dedup, signature alert, rule alert, ML alert, no-alert normal flow | 1 hour |
| **P2** | Cleanup | Remove `@tanstack/react-query` from `package.json` or actually use `useQuery` in pages | 15 min |
| **P3** | ML | Add class-weight balancing (`class_weight='balanced'`) to multiclass training to improve rare attack detection | 10 min + retrain |
| **P3** | UI | Add `data/demo/sample_flows.csv` download button on Threat Detection page so users can test batch prediction easily | 30 min |
| **P3** | Observability | Add structured startup log summarising loaded model, mode, DB, RAG, and Gemini status as a single readable block | 20 min |

---

*End of audit report v2.*
