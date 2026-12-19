# SENTINEL - AI INCIDENT RESPONSE AGENT

## Project Overview

Sentinel is an AI-powered incident response application
integrating Groq AI and Hindsight memory.

## Main Technologies

- Python
- FastAPI
- Streamlit
- Groq AI
- Hindsight Memory
- SQLite
- SQLAlchemy

## Project Structure

incident_response_agent/
    backend/
        ai_engine/
        main.py
        database.py
        models.py
        incidents.db
        requirements.txt

    front end/
        app.py
        api.py
        ui.py
        pages/
        requirements.txt

## Features

1. Incident Submission
2. AI Incident Analysis
3. Historical Incident Memory Retrieval
4. Root Cause Analysis
5. Recommended Troubleshooting
6. Incident History
7. Database Persistence
8. Hindsight Memory Learning Validation
9. Incident Tracking

## Setup Instructions

Python 3.11 is recommended.

### Backend

Open PowerShell:

cd backend

Create environment if necessary:

py -3.11 -m venv venv

Activate:

.\venv\Scripts\Activate.ps1

Install dependencies:

python -m pip install -r requirements.txt

Configure backend/.env with the required API credentials.
Never share the actual .env file publicly.

Run:

python -m uvicorn main:app --host 127.0.0.1 --port 8004

Backend URL:
http://127.0.0.1:8004

Swagger:
http://127.0.0.1:8004/docs

### Frontend

Open another PowerShell terminal:

cd "front end"

Create environment if necessary:

py -3.11 -m venv venv

Activate:

.\venv\Scripts\Activate.ps1

Install dependencies:

python -m pip install -r requirements.txt

Run:

python -m streamlit run app.py --server.port 8501

Frontend URL:
http://localhost:8501

## Testing

The following workflows were tested:

- Backend API startup
- Frontend integration
- Incident submission
- Groq analysis
- Historical incident retrieval
- Database migration
- Incident metadata persistence
- Created date persistence
- Incident History display

## Important

- Keep backend/.env private.
- Do not delete incidents.db.
- Keep database backups.
- Verify engineer-confirmed information before Hindsight learning.
- Review AI recommendations before production changes.

Project: Sentinel AI Incident Response Agent
