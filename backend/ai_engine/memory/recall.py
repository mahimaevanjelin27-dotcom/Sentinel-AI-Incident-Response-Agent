
import re
from ai_engine.config import HINDSIGHT_BANK_ID


def extract_incident_id(text):
    """Extract an incident ID when one exists in a memory."""
    match = re.search(r"\bINC-\d{3,}\b", text.upper())
    return match.group(0) if match else None


def normalize_memory(text):
    """Normalize text to identify exact duplicate snippets."""
    return " ".join(text.lower().split())


def recall_relevant_memories(client, incident):
    """
    Retrieve relevant memories and group snippets by incident ID.

    Distinct snippets from the same incident are preserved.
    Exact duplicate snippets are removed.
    """
    result = client.recall(
        bank_id=HINDSIGHT_BANK_ID,
        query=(
            "Find past incidents similar to this new incident. "
            "Identify matching symptoms, root causes and resolutions.\n\n"
            + incident
        )
    )

    incident_groups = {}
    seen_snippets = set()

    for memory in result.results:
        memory_text = getattr(memory, "text", None)

        if not isinstance(memory_text, str) or not memory_text.strip():
            continue

        memory_text = memory_text.strip()
        normalized = normalize_memory(memory_text)

        incident_id = extract_incident_id(memory_text)

        if incident_id:
            group_key = incident_id
        else:
            group_key = f"UNIDENTIFIED:{normalized}"

        # Remove exact duplicate snippets.
        duplicate_key = (group_key, normalized)

        if duplicate_key in seen_snippets:
            continue

        seen_snippets.add(duplicate_key)

        incident_groups.setdefault(group_key, []).append(memory_text)

    grouped_memories = []

    for group_key, snippets in incident_groups.items():
        if group_key.startswith("UNIDENTIFIED:"):
            heading = "Historical memory (incident ID not identified)"
        else:
            heading = f"Historical incident: {group_key}"

        grouped_memories.append(
            heading + "\n" + "\n".join(
                f"- {snippet}" for snippet in snippets
            )
        )

    return grouped_memories
