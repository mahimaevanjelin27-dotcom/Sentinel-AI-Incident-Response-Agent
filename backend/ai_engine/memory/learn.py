import re
from ai_engine.memory.hindsight_client import get_hindsight_client
from ai_engine.memory.incident_registry import (
    reserve_incident,
    mark_incident_learned
)
from ai_engine.config import HINDSIGHT_BANK_ID


def learn_from_outcome(
    incident_id,
    service,
    symptoms,
    root_cause,
    resolution,
    outcome,
    confirmed_by
):
    fields = {
        "incident_id": incident_id,
        "service": service,
        "symptoms": symptoms,
        "root_cause": root_cause,
        "resolution": resolution,
        "outcome": outcome,
        "confirmed_by": confirmed_by
    }

    for field, value in fields.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(
                f"{field} must be a non-empty string."
            )

    incident_id = incident_id.strip().upper()

    if not re.fullmatch(r"INC-\d{3,}", incident_id):
        raise ValueError("Invalid incident ID format. Expected INC-001.")

    service = service.strip()

    registry_status = reserve_incident(
        incident_id=incident_id,
        service=service
    )

    if registry_status == "learned":
        return {
            "incident_id": incident_id,
            "status": "duplicate",
            "message": (
                f"{incident_id} has already been learned. "
                "No duplicate memory was created."
            )
        }

    

    incident_memory = f"""
CONFIRMED INCIDENT RECORD

Incident ID: {incident_id}
Service: {service}

Symptoms:
{symptoms}

Engineer-confirmed root cause:
{root_cause}

Resolution applied:
{resolution}

Verified outcome:
{outcome}

Confirmation:
This outcome was confirmed by an engineer: {confirmed_by}
"""

    client = get_hindsight_client()

    try:
        client.retain(
            bank_id=HINDSIGHT_BANK_ID,
            content=incident_memory,
            context=(
                f"Engineer-confirmed resolution for "
                f"{incident_id}, service: {service}"
            ),
            document_id=f"incidentiq-{incident_id.lower()}",
            update_mode="replace"
        )

        mark_incident_learned(incident_id)

        return {
            "incident_id": incident_id,
            "status": "learned",
            "message": (
                f"Confirmed outcome for {incident_id} "
                "stored successfully."
            )
        }

    finally:
        client.close()
