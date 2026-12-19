from ai_engine.memory.hindsight_client import get_hindsight_client
from ai_engine.config import HINDSIGHT_BANK_ID

client = get_hindsight_client()

try:
    result = client.list_documents(
        bank_id=HINDSIGHT_BANK_ID,
        q="incidentiq-inc-100003"
    )

    print("Matching documents:", result.total)

    for item in result.items:
        print(item)

finally:
    client.close()