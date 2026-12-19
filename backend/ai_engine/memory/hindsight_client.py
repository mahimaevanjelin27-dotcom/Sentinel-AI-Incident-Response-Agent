
from hindsight_client import Hindsight

from ai_engine.config import (
    HINDSIGHT_API_KEY,
    HINDSIGHT_BASE_URL,
    HINDSIGHT_BANK_ID,
    validate_config
)


def get_hindsight_client():
    validate_config()

    client = Hindsight(
        base_url=HINDSIGHT_BASE_URL,
        api_key=HINDSIGHT_API_KEY,
        timeout=60.0
    )

    return client


def create_memory_bank(client):
    bank = client.create_bank(
        bank_id=HINDSIGHT_BANK_ID,
        name="IncidentIQ Memory",
        background=(
            "Persistent operational memory for IncidentIQ. "
            "Remember software incidents, error patterns, "
            "root causes, attempted fixes and confirmed resolutions."
        )
    )

    return bank
