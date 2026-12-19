
from groq import Groq

from ai_engine.config import GROQ_API_KEY, validate_config


def get_groq_client():
    validate_config()

    client = Groq(
        api_key=GROQ_API_KEY
    )

    return client
