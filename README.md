# Intelligent Predictive Maintenance System

An AI-powered system that reads machine sensor data (temperature, vibration, pressure, voltage, rotational speed) and predicts equipment failures **within the next 24 hours**, so that maintenance can be done before a breakdown instead of on a fixed schedule.

- **Backend:** Python, FastAPI, SQLAlchemy (PostgreSQL on Neon; SQLite fallback), scikit-learn
- **Frontend:** React 18, Vite, React Router, Recharts

## Quick start

You need Python 3.10+ and Node.js 18+.

```bash
# 1. Backend
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # then set DATABASE_URL to your Postgres/Neon URL (omit for local SQLite)
python -m ml.train              # generates training data, trains and saves the model (~20 s)
python -m scripts.seed_db       # optional: loads the 40 machines in ml/data/raw/sensor_data.csv (last week; --hours 0 for all)
uvicorn app.main:app --reload   # API on http://localhost:8000, docs at /docs

# 2. Frontend (in a second terminal)
cd frontend
npm install
npm run dev                     # dashboard on http://localhost:5173
```

To watch the dashboard update live, run this in a third terminal (from `backend/`, with the venv active):

```bash
python -m scripts.simulate_stream --interval 3 --degrade 2
```

It sends one reading per machine every 3 seconds, and starts a failure pattern on 2 random machines so you can watch their risk rise and alerts appear.

**Docker:** `docker compose up --build` runs everything, with the dashboard on http://localhost:3000. The backend reads `DATABASE_URL` from `backend/.env` and trains the model on first start. Demo data is loaded only with `SEED_DEMO_DATA=1 docker compose up --build`.

**Database:** set `DATABASE_URL` in `backend/.env`. Plain `postgresql://` URLs (as Neon gives them) are switched to the psycopg 3 driver automatically. Tables are created on API startup. Without `DATABASE_URL`, a local SQLite file `backend/pdm.db` is used.

## How it works

### 1. Data
`ml/synthetic.py` simulates a fleet of five machine types. Each machine runs near its own baseline values with noise and a daily temperature cycle. At random times one of four **failure modes** begins, and slowly pushes certain sensors away from normal until the machine fails:

| Failure mode | Sensor signature |
|---|---|
| Overheating | temperature rises sharply, slight vibration increase |
| Bearing failure | vibration rises up to 3×, temperature creeps up |
| Pressure failure | pressure drops, vibration increases |
| Electrical failure | voltage drops and becomes unstable, rpm falls |

Each reading is labelled with the failure that happens within the next 24 hours, or `none`. To train on real data instead, provide a CSV with the columns `machine_id, machine_type, timestamp, temperature, vibration, pressure, voltage, rotational_speed, failure_type` and run `python -m ml.train --data your.csv`.

### 2. Features (`ml/features.py`)
For each sensor, over the last 6 readings of the same machine: current value, rolling mean, rolling standard deviation, and change. The machine type is one-hot encoded, giving 21 features in total. The trends matter because a slow rise is a stronger warning sign than a single high value.

### 3. Model (`ml/train.py`)
A Random Forest and a Histogram Gradient Boosting classifier are trained and compared, and the one with the best macro-F1 is saved. The split is **by machine**, so validation machines are never seen in training. Results on the default synthetic data:

| Metric (held-out machines) | Random Forest |
|---|---|
| Failure detection ROC-AUC | 0.96 |
| Recall (failures caught) | 86% |
| Precision | 56% |
| Failure-type macro-F1 | 0.78 |

Each prediction returns a failure probability (1 − P(no failure)), the most likely failure type, and the probability of every outcome.

### 4. Risk levels and alerts
| Probability | Risk | Action |
|---|---|---|
| < 40% | Healthy | routine monitoring |
| 40–70% | Warning | alert raised; schedule maintenance within 48h |
| ≥ 70% | Critical | alert raised or escalated; immediate action |

Thresholds are set in `backend/.env` (`WARNING_THRESHOLD`, `CRITICAL_THRESHOLD`), with matching values in `frontend/src/utils/constants.js`. Only one alert stays active per machine, so a run of high readings doesn't flood the list.

### Data flow
```
Sensor reading ─► POST /api/v1/sensors/readings
                    ├─ stored in sensor_readings
                    ├─ last 6 readings ─► features ─► model ─► prediction stored
                    ├─ machine.status updated (healthy / warning / critical)
                    └─ alert opened or escalated if risk ≥ warning

React dashboard ─► polls /dashboard/summary, /machines, /alerts every 10 s
```

## API

Interactive docs: http://localhost:8000/docs

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/v1/health` | API, database and model status |
| GET / POST | `/api/v1/machines` | List or create machines |
| GET | `/api/v1/machines/types` | Machine types and their nominal sensor values |
| GET / PATCH / DELETE | `/api/v1/machines/{id}` | One machine |
| POST | `/api/v1/sensors/readings` | Ingest a reading (auto-predicts) |
| GET | `/api/v1/sensors/readings/{machine_id}?hours=48` | Reading history |
| POST | `/api/v1/predictions/predict` | Ad-hoc prediction (nothing stored) |
| POST | `/api/v1/predictions/machines/{id}/run` | Re-predict from the latest reading |
| GET | `/api/v1/predictions/machines/{id}` | Prediction history |
| GET | `/api/v1/predictions/model` | Model info and metrics |
| POST | `/api/v1/predictions/model/reload` | Reload the model file after retraining |
| GET | `/api/v1/alerts?status=open` | List alerts |
| PATCH | `/api/v1/alerts/{id}` | Acknowledge or resolve an alert |
| GET | `/api/v1/dashboard/summary` | All dashboard figures in one call |

Example ingest:
```bash
curl -X POST localhost:8000/api/v1/sensors/readings -H 'Content-Type: application/json' \
  -d '{"machine_id": 1, "temperature": 71.2, "vibration": 2.9, "pressure": 6.1, "voltage": 398, "rotational_speed": 2390}'
```
If `API_KEY` is set in `.env`, write endpoints need an `X-API-Key` header.

## Dashboard pages

- **Dashboard:** KPI tiles, a fleet risk trend over 48h, the health distribution, machines at risk and recent alerts.
- **Machines:** a searchable and sortable table filtered by status. You can also add machines here.
- **Machine detail:**
  - Current risk meter, predicted failure, recommendation and the probability of each outcome.
  - Failure probability over time, with the warning and critical thresholds marked.
  - Small-multiple charts for each sensor, over 24h, 48h or 7d.
  - The machine's alerts.
- **Predict:** enter sensor values, or use a preset such as "Bearing wear", to get an instant prediction. You can also see the model's metrics here.
- **Alerts:** open, acknowledged and resolved alerts, with acknowledge and resolve actions.

Every chart has a **Table** toggle that shows the same numbers as text. Statuses always show an icon and a label, not colour alone. Light and dark mode follow the OS setting.

## Tests

```bash
cd backend && source .venv/bin/activate && pip install -r requirements-dev.txt && pytest
```
There are 13 tests covering feature engineering, model inference, machine CRUD, reading ingestion with auto-prediction, alert deduplication and resolution, ad-hoc predictions and the dashboard summary. They use an in-memory database and a small model trained on the fly.

## Folder structure

```
predictive-maintenance-system/
├── backend/
│   ├── app/
│   │   ├── main.py                   # FastAPI app: lifespan (DB + model load), CORS, error handlers
│   │   ├── core/                     # config.py (settings), logging.py, security.py (API key), exceptions.py
│   │   ├── api/
│   │   │   ├── deps.py               # get_db, get_predictor
│   │   │   └── v1/
│   │   │       ├── router.py
│   │   │       └── endpoints/        # health, machines, sensors, predictions, alerts, dashboard
│   │   ├── db/                       # base.py, session.py, init_db.py
│   │   ├── models/                   # Machine, SensorReading, Prediction, Alert (SQLAlchemy)
│   │   ├── schemas/                  # Pydantic request/response models
│   │   ├── services/                 # machine, sensor, prediction, alert, dashboard logic
│   │   └── utils/helpers.py          # risk levels, recommendations, time helpers
│   ├── ml/
│   │   ├── config.py                 # features, labels, paths, hyperparameters
│   │   ├── synthetic.py              # fleet simulator with failure modes
│   │   ├── preprocessing.py          # cleaning and validation
│   │   ├── features.py               # rolling-window feature engineering
│   │   ├── train.py                  # train, compare, save best model
│   │   ├── evaluate.py               # metrics and reports
│   │   ├── predictor.py              # loads model, serves predictions
│   │   ├── data/{raw,processed}/     # datasets (git-ignored)
│   │   ├── artifacts/                # model.joblib (git-ignored)
│   │   ├── reports/                  # training_report.json
│   │   └── notebooks/                # space for EDA notebooks
│   ├── scripts/                      # generate_synthetic_data, seed_db, simulate_stream
│   ├── tests/                        # test_api/, test_ml/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── main.jsx, App.jsx
│   │   ├── routes/AppRoutes.jsx
│   │   ├── api/                      # axios client + one module per resource
│   │   ├── pages/                    # Dashboard, Machines, MachineDetail, Predict, Alerts, NotFound
│   │   ├── components/
│   │   │   ├── layout/               # Layout, Sidebar, Navbar
│   │   │   ├── common/               # StatCard, StatusBadge, RiskBar, DataTableToggle, Loader, ErrorMessage
│   │   │   ├── charts/               # RiskTrend, ProbabilityTrend, SensorTrend, HealthDistribution, Gauge, ChartTooltip
│   │   │   ├── machines/             # MachineTable, MachineCard, MachineForm
│   │   │   ├── alerts/               # AlertList
│   │   │   └── prediction/           # PredictionForm, PredictionResult, ClassProbabilities
│   │   ├── hooks/                    # useFetch, usePolling, useChartColors
│   │   ├── context/AppContext.jsx    # open-alert count, API status
│   │   ├── utils/                    # constants, formatters
│   │   └── styles/global.css         # design tokens (light + dark) and styles
│   ├── vite.config.js                # dev proxy /api -> :8000
│   ├── nginx.conf                    # production proxy for Docker
│   └── Dockerfile
└── docker-compose.yml
```
