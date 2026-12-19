import os
import requests

from pathlib import Path
from urllib.parse import quote
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("HINDSIGHT_API_KEY")

BASE_URL = os.getenv(
    "HINDSIGHT_BASE_URL",
    "https://api.hindsight.ai"
)

BANK_ID = os.getenv(
    "HINDSIGHT_BANK_ID",
    "incidentiq-memory"
)

DOCUMENT_ID = "incidentiq-inc-100003"

if not API_KEY:
    raise ValueError("Hindsight API key missing!")

if not BANK_ID:
    raise ValueError("Hindsight Bank ID missing!")

url = (
    f"{BASE_URL.rstrip('/')}/v1/default/banks/"
    f"{quote(BANK_ID, safe='')}/documents/"
    f"{quote(DOCUMENT_ID, safe='')}"
)

print("Target document:", DOCUMENT_ID)
print("Bank:", BANK_ID)

confirmation = input(
    "Type DELETE incidentiq-inc-100003 to confirm: "
)

if confirmation != "DELETE incidentiq-inc-100003":
    print("Deletion cancelled.")
    raise SystemExit

response = requests.delete(
    url,
    headers={
        "Authorization": f"Bearer {API_KEY}"
    },
    timeout=30
)

print("HTTP Status:", response.status_code)

if response.status_code == 404:
    print("Document is already absent.")

else:
    response.raise_for_status()
    print("Deletion response:")
    print(response.json())

print("Cleanup finished.")