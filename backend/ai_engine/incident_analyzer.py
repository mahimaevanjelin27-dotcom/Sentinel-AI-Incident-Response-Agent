
from ai_engine.memory.hindsight_client import get_hindsight_client
from ai_engine.llm_client import get_groq_client
from ai_engine.memory.recall import recall_relevant_memories
from ai_engine.prompts import INCIDENT_ANALYSIS_PROMPT


def analyze_incident(incident):
    hindsight = get_hindsight_client()
    groq = get_groq_client()

    try:
        # Retrieve and deduplicate historical memories.
        grouped_memories = recall_relevant_memories(
            client=hindsight,
            incident=incident
        )

        if grouped_memories:
            historical_context = "\n\n".join(grouped_memories)
        else:
            historical_context = "No relevant historical incidents found."

        user_prompt = f"""
NEW INCIDENT:
{incident}

HISTORICAL INCIDENT MEMORIES:
{historical_context}

Analyze this incident using the instructions provided.
"""

        response = groq.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": INCIDENT_ANALYSIS_PROMPT
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            temperature=0.3
        )

        return {
            "incident": incident,
            "historical_memories": grouped_memories,
            "analysis": response.choices[0].message.content
        }

    finally:
        hindsight.close()
        groq.close()
