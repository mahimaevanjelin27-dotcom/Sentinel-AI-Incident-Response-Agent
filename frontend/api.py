import requests
import streamlit as st

BASE_URL = "http://127.0.0.1:8004"


# Check Backend Connection
def check_backend():
    try:
        response = requests.get(BASE_URL, timeout=5)
        return response.status_code == 200

    except requests.RequestException:
        return False


# Safe, user-facing messages for submit_incident().
# Raw exception text and raw response bodies are never shown.
MSG_UNREACHABLE = (
    "Unable to reach the Sentinel backend. "
    "Please make sure it is running and try again."
)
MSG_TIMEOUT = "The backend took too long to respond. Please try again."
MSG_REQUEST_FAILED = "The request to the backend failed. Please try again."
MSG_REJECTED = (
    "The incident details were not accepted. "
    "Please review the form and try again."
)
MSG_SERVER_ERROR = (
    "The backend ran into an error while analyzing the incident. "
    "Please try again later."
)
MSG_BAD_RESPONSE = "The backend returned an unexpected response."


def _safe_backend_detail(response):
    """
    Return the backend's own error message only when it is clearly an
    intentional client-error message (HTTP 4xx, except 422 validation
    output): a short, single-line string in the JSON 'detail' field.

    5xx responses are never used because this backend puts raw exception
    text in their 'detail'.
    """
    status = response.status_code

    if status < 400 or status >= 500 or status == 422:
        return None

    try:
        body = response.json()
    except ValueError:
        return None

    if not isinstance(body, dict):
        return None

    detail = body.get("detail")

    if not isinstance(detail, str):
        return None

    detail = detail.strip()

    if not detail or len(detail) > 200 or "\n" in detail:
        return None

    return detail


def _http_error_message(response):
    status = response.status_code

    detail = _safe_backend_detail(response)

    if detail:
        return f"The backend could not process the request: {detail}"

    if status == 422:
        return MSG_REJECTED

    if status >= 500:
        return MSG_SERVER_ERROR

    return MSG_REQUEST_FAILED


# Submit Incident
#
# Returns the backend response (a dict) on success, or None on failure.
# On failure this function shows ONE generic error message itself, so
# callers must not show a second error for a None result.
def submit_incident(category, source, reported_by, description):

    data = {
        "category": category,
        "source": source,
        "reported_by": reported_by,
        "description": description
    }

    try:
        response = requests.post(
            f"{BASE_URL}/incident",
            json=data,
            timeout=120
        )

    except requests.Timeout:
        st.error(MSG_TIMEOUT)
        return None

    except requests.ConnectionError:
        st.error(MSG_UNREACHABLE)
        return None

    except requests.RequestException:
        st.error(MSG_REQUEST_FAILED)
        return None

    if not response.ok:
        st.error(_http_error_message(response))
        return None

    try:
        result = response.json()
    except ValueError:
        st.error(MSG_BAD_RESPONSE)
        return None

    if not isinstance(result, dict):
        st.error(MSG_BAD_RESPONSE)
        return None

    return result


# Get All Incidents
def get_incidents():
    try:
        response = requests.get(
            f"{BASE_URL}/incidents",
            timeout=30
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        return {"error": str(error)}


# Get Single Incident
def get_incident(incident_id):
    try:
        response = requests.get(
            f"{BASE_URL}/incident/{incident_id}",
            timeout=30
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        return {"error": str(error)}


# Hindsight Memory Learning
def learn_incident(
    incident_id,
    service,
    symptoms,
    root_cause,
    resolution,
    outcome,
    confirmed_by,
    engineer_confirmed
):

    data = {
        "service": service,
        "symptoms": symptoms,
        "root_cause": root_cause,
        "resolution": resolution,
        "outcome": outcome,
        "confirmed_by": confirmed_by,
        "engineer_confirmed": engineer_confirmed
    }

    try:
        response = requests.post(
            f"{BASE_URL}/incident/{incident_id}/learn",
            json=data,
            timeout=60
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        return {"error": str(error)}