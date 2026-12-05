# NetSentinel AI — Hybrid LLM-Based Intrusion Detection & Network Security Monitoring Platform

**NetSentinel AI** is a professional Security Operations Center (SOC) platform combining signature-based network intrusion detection, supervised machine learning (Random Forest on UNSW-NB15), Retrieval-Augmented Generation (RAG via ChromaDB & Sentence Transformers), and Large Language Model (Google Gemini) incident investigation.

---

## 1. Architectural Highlights

- **Three Operating Modes:**
  - **Demo Mode:** Synthesizes realistic, clearly labeled network flows and threat scenarios (SYN port scans, SMB EternalBlue exploits, SSH brute force, and data exfiltration) for demonstration without elevated packet capture permissions.
  - **Offline Analysis Mode:** Analyzes supported flow records via CSV upload or PCAP-derived sensor logs.
  - **Live Monitoring Mode:** Tail-ingests structured telemetry from active Suricata (`eve.json`) or Zeek (`conn.log`) sensors with deduplication and log-rotation resilience.
- **Zero-Crash Graceful Degradation:** Detection and monitoring run independently of external cloud services. If the Gemini API key is omitted, local expert reasoning and MITRE ATT&CK guidance are synthesized automatically.
- **Feature Compatibility Layer:** Prevents mismatched live sensor attributes from feeding blindly into trained ML pipelines. If features are incompatible, the system explicitly reports status while preserving valid signature-based findings.

---

## 2. Directory Structure

```text
NetSphere/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── v1/
│   │   │   │   ├── endpoints/
│   │   │   │   │   ├── health.py        # System health & subsystems check
│   │   │   │   │   ├── overview.py      # SOC KPIs, metrics, and charts
│   │   │   │   │   ├── events.py        # Telemetry events query & filtering
│   │   │   │   │   ├── alerts.py        # Alerts management & AI investigation
│   │   │   │   │   ├── analysis.py      # Flow prediction & CSV batch upload
│   │   │   │   │   ├── models.py        # Model metadata & evaluation metrics
│   │   │   │   │   ├── sensors.py       # Ingestion sensors health
│   │   │   │   │   ├── knowledge.py     # RAG document management & search
│   │   │   │   │   └── chat.py          # Grounded AI SOC Analyst chat
│   │   │   │   └── router.py            # API V1 router aggregation
│   │   │   └── websocket.py             # Live telemetry WebSocket broadcaster
│   │   ├── core/                        # Settings & logging configuration
│   │   ├── db/                          # SQLAlchemy session & table init
│   │   ├── models/                      # Database models (events, alerts, docs)
│   │   ├── schemas/                     # Pydantic validation schemas
│   │   ├── services/
│   │   │   ├── ingestion/               # Suricata & Zeek log parsers + tailer
│   │   │   ├── detection/               # Rule engine & alert correlation
│   │   │   ├── ml/                      # Model loader & feature compatibility
│   │   │   ├── rag/                     # ChromaDB & Sentence Transformers
│   │   │   ├── llm/                     # Gemini service & offline synthesis
│   │   │   └── demo/                    # Synthetic telemetry generator
│   │   └── main.py                      # FastAPI lifespan application entry
│   ├── tests/                           # 11 unit tests with pytest
│   ├── migrations/                      # Alembic database migrations
│   ├── alembic.ini
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── components/                  # Layout, Header, Sidebar, Badges
│   │   ├── hooks/                       # WebSocket hook with pause/resume
│   │   ├── lib/                         # Typed API client
│   │   ├── pages/                       # 8 SOC operations pages (A through H)
│   │   ├── types/                       # TypeScript interfaces
│   │   ├── App.tsx                      # Router & layout provider
│   │   ├── index.css                    # Tailwind CSS & custom styling
│   │   └── main.tsx                     # React DOM entry
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── tsconfig.json
├── ml/
│   ├── training/                        # Model training script
│   ├── artifacts/                       # Fitted model & metadata
│   └── reports/                         # Evaluation JSON metrics
├── knowledge_base/
│   └── mitre_att&ck_briefs.md           # Trusted MITRE ATT&CK guidance
├── sensor/
│   ├── suricata/eve.json                # Sample Suricata EVE JSON feed
│   └── zeek/conn.log                    # Sample Zeek JSON conn.log feed
├── docker-compose.yml                   # PostgreSQL container definition
├── .env.example
├── .env
├── .gitignore
└── README.md
```

---

## 3. Quickstart & Windows PowerShell Setup Guide

### Step 1: Clone / Navigate to Workspace
```powershell
cd c:\Users\ACER\OneDrive\Desktop\NetSphere
```

### Step 2: Environment Configuration
Copy the example environment configuration:
```powershell
Copy-Item .env.example .env
```
*(Optional: Add your `GEMINI_API_KEY` in `.env` to enable full conversational LLM reasoning. NetSentinel operates with local expert synthesis if left blank.)*

### Step 3: Run Database (Optional PostgreSQL via Docker)
By default, NetSentinel uses an embedded SQLite database (`netsentinel.db`) for zero-configuration local development. To use PostgreSQL:
```powershell
docker compose up -d db
```
Then update `DATABASE_URL` in `.env`:
```text
DATABASE_URL=postgresql+psycopg2://netsentinel:netsentinel_secure_password@localhost:5432/netsentinel
```

### Step 4: Verify or Retrain the ML Model (Optional)
The Random Forest classifier artifact is pre-trained and saved in `ml/artifacts/rf_model.joblib`. To retrain on UNSW-NB15 or synthetic baseline:
```powershell
python ml/training/train_random_forest.py --synthetic
```

### Step 5: Start the FastAPI Backend
```powershell
cd backend
python -m uvicorn app.main:app --reload --port 8000
```
- API Documentation (Swagger UI): `http://127.0.0.1:8000/docs`
- Health Endpoint: `http://127.0.0.1:8000/api/v1/health`

### Step 6: Start the React Frontend (in a separate terminal)
```powershell
cd frontend
npm run dev
```
Open your browser at: **`http://localhost:5173`**

---

## 4. Running Network Sensors (Suricata & Zeek) on Windows

Because Suricata and Zeek are native packet sniffers for Linux, run them on Windows using Docker Desktop or WSL2 with shared volume mounts:

### Option A: Suricata via Docker
```powershell
docker run -d --name suricata --net=host -v ${PWD}\sensor\suricata:/var/log/suricata jasonish/suricata:latest -i eth0
```

### Option B: Zeek via WSL2 (Ubuntu)
```bash
sudo apt-get install zeek
zeek -i eth0 LogAscii::use_json=T -C /mnt/c/Users/ACER/OneDrive/Desktop/NetSphere/sensor/zeek/conn.log
```
Set `NETSENTINEL_MODE=live` in `.env` to consume real events.

---

## 5. Testing and Validation

Run the backend unit test suite:
```powershell
python -m pytest backend/tests
```
**Results:** 11 passed (100% pass rate).

Build the frontend for production:
```powershell
cd frontend
npm run build
```
**Results:** Successfully built with zero TypeScript errors.

