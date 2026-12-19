# Architecture and file placement

## Runtime components

- `backend/main.py`: FastAPI application and HTTP endpoints.
- `backend/database.py`, `backend/models.py`: SQLAlchemy setup and incident persistence.
- `backend/ai_engine/`: Groq/Hindsight analysis and learning logic.
- `frontend/app.py`: active Streamlit application shell.
- `frontend/api.py`: HTTP client for the FastAPI backend.
- `frontend/ui.py`: shared Streamlit styling and layout helpers.
- `frontend/pages/`: active Streamlit multipage screens.

## Preserved data

- `backend/incidents.db` is the application incident database.
- `backend/ai_engine/memory/incident_registry.db` tracks memory-learning status.

Both databases were copied byte-for-byte from the uploaded archive. They remain in their original relative locations so existing path configuration continues to work.

## Archived UI copies

`frontend/archive/` contains the two distinct redesigned UI snapshots (one API-connected and one session-state demo), plus unused page files removed from Streamlit's active `pages/` navigation. They are retained for reference and are not imported by the active app.

## Scope of this reorganization

Folder names and project documentation were cleaned up, the launcher was updated for `frontend/`, and missing dependency declarations were added. Existing backend/frontend application logic was not refactored. No API keys were copied into the new package.
