
import os
from dotenv import load_dotenv

load_dotenv()

HINDSIGHT_API_KEY = os.getenv("HINDSIGHT_API_KEY")

HINDSIGHT_BASE_URL = os.getenv(
    "HINDSIGHT_BASE_URL",
    "https://api.hindsight.vectorize.io"
)

HINDSIGHT_BANK_ID = os.getenv(
    "HINDSIGHT_BANK_ID",
    "incidentiq-memory"
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


def validate_config():
    required = {
        "HINDSIGHT_API_KEY": HINDSIGHT_API_KEY,
        "GROQ_API_KEY": GROQ_API_KEY,
    }

    missing = [
        key for key, value in required.items()
        if not value
    ]

    if missing:
        raise ValueError(
            f"Missing environment variables: {', '.join(missing)}"
        )
