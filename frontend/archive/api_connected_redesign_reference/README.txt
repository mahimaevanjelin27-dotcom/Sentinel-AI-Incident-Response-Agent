# Incident Response Agent — redesigned Streamlit UI

## Included
- `app.py` — dashboard
- `ui.py` — shared dark SOC theme
- `pages/analyze_incident.py`
- `pages/incident_history.py`
- `pages/AI_recommendations.py`
- `pages/automated_response.py`

## Setup
1. Keep the folder structure exactly as shown.
2. Install dependencies if needed:
   `pip install streamlit pandas`
3. Open PowerShell in this folder.
4. Run:
   `python -m streamlit run app.py`

## Notes
- This is a Streamlit frontend redesign using the existing rule-based demo logic.
- Incident history is stored in Streamlit session state, not a permanent database.
- Automated response is a checklist/plan only; it does not execute actions on external systems.
- Dashboard displays demonstration rows until incidents are recorded in the current session.
