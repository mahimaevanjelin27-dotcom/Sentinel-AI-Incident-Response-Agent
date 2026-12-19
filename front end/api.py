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


# Submit Incident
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

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        st.error(f"Backend connection error: {error}")
        return None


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