"""Conservative, read-only filtering and classification of Hindsight memories."""

import re
import sqlite3
from pathlib import Path
from difflib import SequenceMatcher

from ai_engine.config import HINDSIGHT_BANK_ID

INCIDENT_RE = re.compile(r"\bINC-\d{3,}\b", re.I)
WORD_RE = re.compile(r"[a-z][a-z0-9_-]{2,}", re.I)
STOP_WORDS = {
    "about", "after", "again", "also", "been", "being", "between",
    "could", "does", "during", "from", "have", "into", "more", "most",
    "other", "over", "same", "some", "than", "that", "their", "there",
    "these", "they", "this", "those", "through", "under", "using", "were",
    "what", "when", "where", "which", "while", "with", "would", "your",
    "incident", "service", "error", "issue", "system", "problem", "reported",
    "symptoms", "root", "cause", "resolution", "confirmed", "historical",
}
TEST_MARKERS = (
    "synthetic validation scenario", "test incident", "dummy memory",
    "placeholder memory", "sample incident", "unit test fixture",
    "for testing only", "do not use - test", "incident 1234",
)
PLACEHOLDERS = {"unknown", "n/a", "na", "none", "null", "tbd", "todo", "test", "dummy", "placeholder"}


def _get(value, name, default=None):
    if isinstance(value, dict):
        return value.get(name, default)
    return getattr(value, name, default)


def _memory_records(result):
    """Accept the SDK's common result container shapes without assuming optional fields."""
    records = _get(result, "results")
    if records is None:
        records = _get(result, "memories")
    if records is None and isinstance(result, (list, tuple)):
        records = result
    if records is None:
        return []
    if isinstance(records, (list, tuple)):
        return list(records)
    try:
        return list(records)
    except TypeError:
        return []


def _text(record):
    value = _get(record, "text")
    if isinstance(value, str):
        return value.strip()
    # Some clients may return plain strings; this is safe and avoids stringifying objects.
    return record.strip() if isinstance(record, str) else ""


def _normalize(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _incident_ids(value):
    return list(dict.fromkeys(m.upper() for m in INCIDENT_RE.findall(value or "")))


def extract_incident_id(text):
    ids = _incident_ids(text)
    return ids[0] if len(ids) == 1 else None


def _record_incident_id(record, text):
    # Prefer the stable document_id written by learn.py; optional fields are guarded.
    document_id = _get(record, "document_id")
    ids = _incident_ids(str(document_id)) if document_id else []
    if len(ids) == 1:
        return ids[0]
    context = _get(record, "context")
    ids = _incident_ids(str(context)) if context else []
    if len(ids) == 1:
        return ids[0]
    return extract_incident_id(text)


def _registry_rows():
    """Read the existing local registry without creating or migrating it."""
    try:
        from ai_engine.memory.incident_registry import DB_PATH
        path = Path(DB_PATH)
        if not path.is_file():
            return []
        connection = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True, timeout=2)
        try:
            return connection.execute(
                "SELECT incident_id, service FROM incidents"
            ).fetchall()
        finally:
            connection.close()
    except (OSError, sqlite3.Error):
        return []


def _known_services():
    return sorted({str(service).strip() for _, service in _registry_rows() if service}, key=len, reverse=True)


def _service_from_text(text, known_services):
    match = re.search(r"(?im)^\s*service\s*:\s*([^\n]+)", text or "")
    if match and match.group(1).strip():
        return match.group(1).strip().rstrip(".,;")
    for service in known_services:
        if re.search(r"(?<!\w)" + re.escape(service) + r"(?!\w)", text, re.I):
            return service
    # Only accept a clear service-like name, not arbitrary title-case phrases.
    match = re.search(r"\b([A-Z][A-Za-z0-9]+(?:\s+[A-Z][A-Za-z0-9]+){0,2}\s+(?:Service|API|Gateway|Database))\b", text or "")
    return match.group(1).strip() if match else None


def _record_service(record, text, known_services):
    service = _service_from_text(text, known_services)
    if service:
        return service
    context = _get(record, "context")
    if isinstance(context, str):
        match = re.search(r"\bservice\s*:\s*([^,;\n]+)", context, re.I)
        if match:
            return match.group(1).strip()
    # Registry lookup is read-only and keyed by the stable incident ID.
    incident_id = _record_incident_id(record, text)
    if incident_id:
        for registered_id, registered_service in _registry_rows():
            if str(registered_id).upper() == incident_id:
                return registered_service
    return None


def _current_service(incident, known_services):
    return _service_from_text(incident, known_services)


def _is_valid_memory(text):
    if not text or len(text) < 25:
        return False
    normalized = _normalize(text)
    if normalized in PLACEHOLDERS or any(marker in text.lower() for marker in TEST_MARKERS):
        return False
    if len(WORD_RE.findall(text)) < 4:
        return False
    return True


def _terms(text):
    return {w.lower() for w in WORD_RE.findall(text) if w.lower() not in STOP_WORDS and len(w) > 2}


def _is_relevant(memory_text, incident, same_service):
    if same_service:
        return True
    incident_terms = _terms(incident)
    memory_terms = _terms(memory_text)
    if not incident_terms or not memory_terms:
        return False
    # Require a small amount of specific lexical overlap; no score fields are assumed.
    overlap = incident_terms & memory_terms
    return len(overlap) >= 2 or (len(overlap) == 1 and len(next(iter(overlap))) >= 8)


def _near_duplicate(candidate, existing):
    a, b = _normalize(candidate), _normalize(existing)
    if not a or not b:
        return True
    if a == b or a in b or b in a:
        return True
    return SequenceMatcher(None, a, b).ratio() >= 0.90


def _label(memory_service, current_service):
    if not memory_service or not current_service:
        return "SERVICE-UNKNOWN"
    return "SAME-SERVICE" if memory_service.casefold() == current_service.casefold() else "CROSS-SERVICE"


def recall_memory_evidence(client, incident):
    """Return filtered structured evidence. This function performs recall only; it never writes/deletes."""
    result = client.recall(
        bank_id=HINDSIGHT_BANK_ID,
        query=("Find past incidents similar to this new incident. Identify matching symptoms, root causes and resolutions.\n\n" + incident),
    )
    records = _memory_records(result)
    known_services = _known_services()
    current_service = _current_service(incident, known_services)

    groups = {}
    removed = {"invalid_or_test": 0, "irrelevant": 0, "duplicates": 0}
    for record in records:
        snippet = _text(record)
        if not _is_valid_memory(snippet):
            removed["invalid_or_test"] += 1
            continue
        incident_id = _record_incident_id(record, snippet)
        service = _record_service(record, snippet, known_services)
        evidence_label = _label(service, current_service)
        if not _is_relevant(snippet, incident, evidence_label == "SAME-SERVICE"):
            removed["irrelevant"] += 1
            continue
        key = incident_id or f"UNIDENTIFIED:{(service or 'unknown').casefold()}"
        group = groups.setdefault(key, {"incident_id": incident_id, "service": service, "label": evidence_label, "snippets": []})
        # Prefer known service metadata if an earlier snippet lacked it.
        if not group["service"] and service:
            group["service"] = service
            group["label"] = evidence_label
        if any(_near_duplicate(snippet, old) for old in group["snippets"]):
            removed["duplicates"] += 1
            continue
        group["snippets"].append(snippet[:600])

    ordered = sorted(
        groups.values(),
        key=lambda g: (0 if g["label"] == "SAME-SERVICE" else 1 if g["label"] == "CROSS-SERVICE" else 2),
    )
    # At most five identified incidents. Unidentified snippets are one pooled group and never count as incidents.
    selected, identified_count = [], 0
    for group in ordered:
        if group["incident_id"]:
            if identified_count >= 5:
                continue
            identified_count += 1
        if len(selected) >= 7:
            break
        selected.append(group)

    evidence = []
    for group in selected:
        evidence.append({
            "incident_id": group["incident_id"],
            "service": group["service"],
            "label": group["label"],
            "snippets": group["snippets"][:4],
        })
    return {
        "current_service": current_service,
        "groups": evidence,
        "unique_incident_count": len({g["incident_id"] for g in evidence if g["incident_id"]}),
        "removed": removed,
    }


def recall_relevant_memories(client, incident):
    """Backward-compatible string-list interface consumed by the existing frontend."""
    evidence = recall_memory_evidence(client, incident)
    formatted = []
    for group in evidence["groups"]:
        if group["incident_id"]:
            heading = f"Historical incident: {group['incident_id']} [{group['label']}]"
        else:
            heading = f"Historical memory (incident ID not identified) [{group['label']}]"
        formatted.append(heading + "\n" + "\n".join(f"- {snippet}" for snippet in group["snippets"]))
    return formatted
