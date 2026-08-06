# RoadAI — Accident Severity Prediction

Interactive ML dashboard for Israeli road-accident severity prediction  
(`קלה` / `קשה` / `קטלנית`).

**Stack (this project only):**

- Backend: FastAPI + SQLAlchemy + MySQL + CatBoost + scikit-learn + PyProj  
- Frontend: **vanilla HTML / CSS / JavaScript + Plotly** (no React, no Streamlit)

Do not use other folders (e.g. a separate React project). Everything you need is in `frontPorj`.

## Project architecture

```
frontPorj/
├── main.py                # FastAPI entry: python main.py
├── app.py                 # Legacy launcher → main:app
├── config.ini             # MySQL credentials (local, gitignored)
├── config.ini.example
├── requirements.txt
├── accident_model.cbm     # Created after POST /train
├── app/
│   ├── api/               # HTTP routes
│   ├── db/
│   ├── exception/
│   ├── ml/                # Train / predict / preprocess / model cache
│   ├── model/
│   ├── repositories/
│   ├── schema/
│   ├── services/
│   └── utils/
└── frontend/              # Vanilla dashboard
    ├── index.html
    ├── style.css
    └── js/
        ├── api.js
        ├── charts.js
        └── app.js
```

## Installation

```bash
cd frontPorj
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Copy `config.ini.example` → `config.ini` and set your MySQL settings (or use the local `config.ini` if you already have one).

## Running the backend

```bash
python main.py
```

- API: http://127.0.0.1:8000  
- Swagger: http://127.0.0.1:8000/docs  
- Dashboard (same origin): http://127.0.0.1:8000/ui/  
- Health: http://127.0.0.1:8000/health  

On startup the server loads `accident_model.cbm` into memory if it exists (no retrain per request).

### Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/health` | Liveness |
| POST | `/train` | Train model → `auc_cb`, `accuracy`, `report` |
| POST | `/predict` | Severity + confidence |
| POST | `/save` | Save prediction with actual severity |
| GET | `/history` | History table data |
| GET | `/dashboard` | Accident tables for stats fallback |
| GET | `/metrics` | Accuracy / Precision / Recall / F1 / AUC + curves |
| GET | `/feature-importance` | Feature importance |
| GET | `/confusion-matrix` | Confusion matrix |
| GET | `/model-info` | Model readiness |

## Running the frontend

**Recommended (no CORS issues):** open the UI served by FastAPI:

http://127.0.0.1:8000/ui/

**Alternative:**

```bash
cd frontend
python -m http.server 5500
```

Open http://127.0.0.1:5500 and set **API** in the top bar to `http://127.0.0.1:8000`.

### Dashboard pages

1. **Home** — intro + API health badge  
2. **Model** — Train + Accuracy / Precision / Recall / F1 / ROC AUC + report  
3. **Prediction** — feature form → predict → confidence % (Plotly gauge) → save  
4. **Statistics** — class distribution + history table  
5. **Visualizations** — Plotly CM, ROC, PR, feature importance  
6. **About** — project notes  

## Dashboard screenshots

Add screenshots after a successful local run:

1. `docs/screenshots/model.png`  
2. `docs/screenshots/prediction.png`  
3. `docs/screenshots/visualizations.png`  

## Notes

- Severity labels must be exactly: `קלה`, `קשה`, `קטלנית`.  
- Latitude/Longitude fields expect **ITM-style** values.  
- Train once (Model page) before predicting if no `.cbm` file exists.  
- Frontend talks to FastAPI over REST only — no React build step.
