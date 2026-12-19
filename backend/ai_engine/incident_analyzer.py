from ai_engine.memory.hindsight_client import get_hindsight_client
from ai_engine.llm_client import get_groq_client
from ai_engine.memory.recall import recall_memory_evidence
from ai_engine.prompts import INCIDENT_ANALYSIS_PROMPT


def analyze_incident(incident):
    hindsight = get_hindsight_client()
    groq = get_groq_client()

    try:
        evidence = recall_memory_evidence(client=hindsight, incident=incident)
        grouped_memories = []
        for group in evidence["groups"]:
            if group["incident_id"]:
                heading = f"Historical incident: {group['incident_id']} [{group['label']}]"
            else:
                heading = f"Historical memory (incident ID not identified) [{group['label']}]"
            grouped_memories.append(heading + "\n" + "\n".join(f"- {s}" for s in group["snippets"]))

        label_counts = {label: sum(g["label"] == label for g in evidence["groups"]) for label in ("SAME-SERVICE", "CROSS-SERVICE", "SERVICE-UNKNOWN")}
        if label_counts["SAME-SERVICE"]:
            history_ceiling = "MEDIUM: history is same-service but is not direct diagnostic proof."
        elif evidence["groups"]:
            history_ceiling = "LOW: retrieved history is cross-service or service-unknown."
        else:
            history_ceiling = "LOW: no useful historical evidence was retrieved; assess current-incident evidence only."

        evidence_summary = (
            f"Current service identified: {evidence['current_service'] or 'unknown'}.\n"
            f"Unique identified historical incidents: {evidence['unique_incident_count']}.\n"
            f"Evidence groups by label: {label_counts}.\n"
            f"Filtered memories: {evidence['removed']}.\n"
            f"Historical-evidence confidence ceiling: {history_ceiling}"
        )
        historical_context = "\n\n".join(grouped_memories) if grouped_memories else "No useful historical memories found."
        user_prompt = f"""
NEW INCIDENT:
{incident}

HISTORICAL EVIDENCE SUMMARY:
{evidence_summary}

HISTORICAL INCIDENT MEMORIES:
{historical_context}

Analyze the incident. Base confidence primarily on direct evidence in the new incident. Historical evidence is supporting context only.
"""
        response = groq.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": INCIDENT_ANALYSIS_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
        )
        return {
            "incident": incident,
            "historical_memories": grouped_memories,
            "analysis": response.choices[0].message.content,
        }
    finally:
        hindsight.close()
        groq.close()
