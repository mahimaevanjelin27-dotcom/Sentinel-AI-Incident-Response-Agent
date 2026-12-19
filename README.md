# SENTINEL — AI Incident Response Agent

Sentinel combines a FastAPI backend, a Streamlit frontend, Groq analysis, Hindsight memory, and SQLite persistence.

## Clean project layout

```text
Sentinel/
├── README.md
├── ARCHITECTURE.md
├── .gitignore
├── start_sentinel.ps1
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── incidents.db                 # existing application data; preserved
│   ├── .env.example                 # copy to .env and add credentials
│   ├── requirements.txt
│   └── ai_engine/
│       ├── agent.py
│       ├── config.py
│       ├── incident_analyzer.py
│       ├── llm_client.py
│       ├── prompts.py
│       └── memory/
│           ├── hindsight_client.py
│           ├── incident_registry.py
│           ├── incident_registry.db # existing registry data; preserved
│           ├── learn.py
│           └── recall.py
└── frontend/
    ├── app.py
    ├── api.py
    ├── ui.py
    ├── requirements.txt
    ├── pages/                       # active Streamlit pages
    └── archive/                     # old UI snapshots and unused pages
```

## Setup (Windows PowerShell)

### 1. Backend

```powershell
cd backend
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `backend/.env` and add your own Groq and Hindsight API keys. Do not share or commit this file.

Start the API from the `backend` directory:

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8004
```

API docs: http://127.0.0.1:8004/docs

### 2. Frontend (second PowerShell terminal)

```powershell
cd frontend
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.port 8501
```

Frontend: http://localhost:8501

### 3. Optional launcher

After creating both virtual environments and configuring `backend/.env`, run `start_sentinel.ps1` from the project root.

## Important data and safety notes

- Existing SQLite databases are included and were not migrated or rewritten during organization.
- Do not delete `backend/incidents.db` or `backend/ai_engine/memory/incident_registry.db` without making a backup.
- The folders under `frontend/archive/` are two reference snapshots (an API-connected redesign and a session-state demo), not active Streamlit pages.
- Verify engineer-confirmed information before storing it in Hindsight.
- Review AI recommendations before production changes.
- Rotate API keys if any previous archive containing `.env` was shared.

## Known items noticed during file review

- The backend Hindsight client currently defaults to the older `https://api.hindsight.vectorize.io` URL in `ai_engine/config.py`. The supplied `.env.example` uses `https://api.hindsight.ai`; verify the endpoint before running. The application code itself was not changed as part of this file-organization pass.
- The backend's Hindsight learning code and prompts still use the IncidentIQ naming/default bank. This was preserved rather than silently renaming or migrating any existing memory bank.
- The Streamlit frontend contains historical UI snapshots in `frontend/archive/`; use the root `frontend/app.py` as the active backend-connected frontend.


## Frontend design system

The Streamlit frontend uses `frontend/ui.py` for the shared dark operations theme and page header. `frontend/components.py` contains escaped HTML building blocks, while `frontend/helpers.py` normalizes incident data and parses analysis/evidence for display. These modules are presentation-only; they do not change backend API behavior or Hindsight memory.
