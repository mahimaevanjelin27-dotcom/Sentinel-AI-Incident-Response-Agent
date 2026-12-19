"""
Pure data helpers for the Sentinel frontend.

Nothing here imports Streamlit, so every function can be unit-tested on
its own. The pages and ui.py call these helpers; they never change what
the backend returned, they only normalise it for display.
"""

import re
from datetime import datetime

NOT_AVAILABLE = "Not available"

SEVERITY_ORDER = ["Critical", "High", "Medium", "Low"]
STATUS_ORDER = ["Open", "Investigating", "Resolved"]


# ---------------------------------------------------------------------
# Generic value helpers
# ---------------------------------------------------------------------

def text(value, default=NOT_AVAILABLE):
    """Clean display string, or a default for missing/empty values."""
    if value is None:
        return default

    cleaned = str(value).strip()

    return cleaned if cleaned else default


def get_value(item, *keys, default="Not provided"):
    """First non-empty value among several possible keys."""
    if not isinstance(item, dict):
        return default

    for key in keys:
        value = item.get(key)

        if value is not None and value != "":
            return value

    return default


def escape_md(value):
    """Stop '$' from being rendered as LaTeX in Streamlit markdown."""
    return str(value).replace("$", "\\$")


def safe_file_part(value):
    """Keep only characters that are safe in a file name."""
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "", text(value, default=""))
    return cleaned or "unknown"


def format_date(value, default=NOT_AVAILABLE):
    """Format a backend ISO timestamp (naive UTC) for display."""
    raw = text(value, default=default)

    if raw == default:
        return raw

    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return raw

    return parsed.strftime("%d %b %Y, %H:%M") + " UTC"


def truncate(value, limit=90):
    cleaned = " ".join(text(value, default="").split())

    if len(cleaned) <= limit:
        return cleaned

    return cleaned[: limit - 1].rstrip() + "\u2026"


# ---------------------------------------------------------------------
# Incident list handling
# ---------------------------------------------------------------------

def extract_incident_list(result):
    """
    Turn a get_incidents() result into (records, error_text).

    api.get_incidents() returns a list on success or {"error": "..."}.
    Other dict shapes ({"incidents": [...]} / {"data": [...]}) are also
    accepted, as the original pages did.
    """
    if isinstance(result, dict) and "error" in result:
        return [], text(result.get("error"), default="Unknown error")

    if isinstance(result, dict):
        result = result.get("incidents", result.get("data", []))

    if not isinstance(result, list):
        return [], None

    return [item for item in result if isinstance(item, dict)], None


def normalize_incident(item):
    """
    One incident as a flat dict with consistent keys.

    Accepts the backend's lowercase keys as well as the capitalised keys
    the older pages tolerated ('Type', 'Severity', ...).
    """
    return {
        "id": get_value(item, "id", "ID", default=None),
        "category": get_value(
            item, "category", "Category", "Type", default="Unknown"
        ),
        "severity": get_value(
            item, "severity", "Severity", default="Not assessed"
        ),
        "status": get_value(item, "status", "Status", default="Open"),
        "source": get_value(item, "source", "Source", default="Not provided"),
        "reported_by": get_value(
            item, "reported_by", "Reported By", default="Not provided"
        ),
        "description": get_value(
            item, "description", "Description", default="No description"
        ),
        "analysis": get_value(
            item, "analysis", "Analysis", default="No analysis available"
        ),
        "created_at": get_value(
            item, "created_at", "Date", default=NOT_AVAILABLE
        ),
    }


def count_by(values, order=None):
    """
    Count occurrences, case-insensitively, as [(label, count)].

    Labels in `order` come first (in that order, only if present);
    anything else follows by descending count.
    """
    counts = {}
    labels = {}

    for value in values:
        label = text(value, default="Unknown")
        key = label.casefold()
        counts[key] = counts.get(key, 0) + 1
        labels.setdefault(key, label)

    ordered = []

    for wanted in order or []:
        key = wanted.casefold()

        if key in counts:
            ordered.append((wanted, counts.pop(key)))

    rest = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
    ordered.extend((labels[key], count) for key, count in rest)

    return ordered


def severity_rank(severity):
    """Sort key: Critical first, unknown values last."""
    names = [s.casefold() for s in SEVERITY_ORDER]
    value = text(severity, default="").casefold()

    return names.index(value) if value in names else len(names)


# ---------------------------------------------------------------------
# AI analysis parsing
# ---------------------------------------------------------------------

# Section headings the analysis prompt asks the model to use.
ANALYSIS_SECTIONS = {
    "INCIDENT SUMMARY": "summary",
    "POSSIBLE ROOT CAUSES": "causes",
    "RELEVANT HISTORICAL EVIDENCE": "history",
    "RECOMMENDED TROUBLESHOOTING STEPS": "steps",
    "CONFIDENCE AND UNCERTAINTIES": "confidence",
}

_NAMES = "|".join(re.escape(name) for name in ANALYSIS_SECTIONS)

# '## INCIDENT SUMMARY', '**INCIDENT SUMMARY:**', 'INCIDENT SUMMARY:' and
# '**INCIDENT SUMMARY:** text on the same line'. Prose that merely starts
# with the same words (no colon, not alone on the line) does not match.
_SECTION_ALONE = re.compile(
    r"^\s*(?:#{1,6}\s*)?(?:\d+[.)]\s*)?[*_`]*\s*(" + _NAMES + r")"
    r"\s*[*_`]*\s*:?\s*[*_`]*\s*$",
    re.IGNORECASE,
)
_SECTION_INLINE = re.compile(
    r"^\s*(?:#{1,6}\s*)?(?:\d+[.)]\s*)?[*_`]*\s*(" + _NAMES + r")"
    r"\s*[*_`]*\s*:\s*[*_`]*\s*(\S.*)$",
    re.IGNORECASE,
)


def parse_analysis_sections(analysis):
    """
    Split an AI analysis into its known sections.

    Returns {"preamble": str, "sections": [(key, heading, body), ...]}
    or None when fewer than two known headings are found (for example
    the plain fallback analysis); callers then show the text unchanged.
    No text is dropped: everything before the first heading is kept as
    the preamble and everything after a heading belongs to its section.
    """
    if not isinstance(analysis, str) or not analysis.strip():
        return None

    preamble = []
    sections = []
    in_fence = False

    for line in analysis.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence

        match = None if in_fence else (
            _SECTION_ALONE.match(line) or _SECTION_INLINE.match(line)
        )

        if match:
            heading = match.group(1).upper()
            sections.append(
                [ANALYSIS_SECTIONS[heading], heading, []]
            )

            if match.lastindex and match.lastindex >= 2:
                sections[-1][2].append(match.group(2))

        elif sections:
            sections[-1][2].append(line)

        else:
            preamble.append(line)

    if len(sections) < 2:
        return None

    return {
        "preamble": "\n".join(preamble).strip(),
        "sections": [
            (key, heading, "\n".join(body).strip())
            for key, heading, body in sections
        ],
    }


_CONF_BEFORE_WORD = re.compile(
    r"\b(High|Medium|Low)(?=\**[ -]confidence\b)"
)
_CONF_AFTER_LABEL = re.compile(
    r"(?i)(\bconfidence(?:\s+level)?\s*\**\s*[:\-\u2013\u2014]\s*\**\s*)"
    r"(High|Medium|Low)\b"
)


def _conf_span(level):
    return (
        f'<span class="sx-conf sx-conf-{level.lower()}">'
        f"{level.capitalize()}</span>"
    )


def highlight_confidence(markdown):
    """
    Wrap confidence levels in badge spans, without changing the wording.

    Only 'High/Medium/Low confidence' and 'Confidence: High/Medium/Low'
    are touched, so 'high availability' or 'low disk space' are not.
    Fenced code blocks are left alone.
    """
    if not isinstance(markdown, str):
        return markdown

    out = []
    in_fence = False

    for line in markdown.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue

        if not in_fence:
            line = _CONF_BEFORE_WORD.sub(
                lambda m: _conf_span(m.group(1)), line
            )
            line = _CONF_AFTER_LABEL.sub(
                lambda m: m.group(1) + _conf_span(m.group(2)), line
            )

        out.append(line)

    return "\n".join(out)


def confidence_levels_mentioned(markdown):
    """Levels the analysis itself states, in order, without repeats."""
    if not isinstance(markdown, str):
        return []

    found = []

    for pattern in (_CONF_BEFORE_WORD, _CONF_AFTER_LABEL):
        for match in pattern.finditer(markdown):
            level = match.group(match.lastindex).capitalize()

            if level not in found:
                found.append(level)

    return [lvl for lvl in ("High", "Medium", "Low") if lvl in found]


# ---------------------------------------------------------------------
# Historical memory parsing
# ---------------------------------------------------------------------

LABELS = ("SAME-SERVICE", "CROSS-SERVICE", "SERVICE-UNKNOWN")

_MEMORY_HEADING = re.compile(
    r"^Historical\s+(?:incident:\s*(?P<id>INC-\d+)|memory\b[^\[]*?)\s*"
    r"(?:\[\s*(?P<label>SAME-SERVICE|CROSS-SERVICE|SERVICE-UNKNOWN)"
    r"\s*\|\s*memory service:\s*(?P<service>.*?)\s*\])?\s*$",
    re.IGNORECASE,
)

_RECORD_FIELDS = {
    "symptoms": "symptoms",
    "engineer-confirmed root cause": "root_cause",
    "resolution applied": "resolution",
    "verified outcome": "outcome",
    "confirmation": "confirmation",
}

_RECORD_LINE = re.compile(
    r"^(Incident ID|Service|Symptoms|Engineer-confirmed root cause|"
    r"Resolution applied|Verified outcome|Confirmation)\s*:\s*(.*)$",
    re.IGNORECASE,
)


def parse_record(snippet):
    """
    Parse a stored 'CONFIRMED INCIDENT RECORD' into its fields.

    Returns None when the snippet is not in that layout, so free-text
    memories are shown as they are.
    """
    if not isinstance(snippet, str):
        return None

    fields = {}
    current = None

    for line in snippet.splitlines():
        stripped = line.strip()

        if stripped.upper() == "CONFIRMED INCIDENT RECORD":
            continue

        match = _RECORD_LINE.match(stripped)

        if match:
            name = match.group(1).lower()
            key = (
                "incident_id" if name == "incident id"
                else "service" if name == "service"
                else _RECORD_FIELDS[name]
            )
            fields[key] = [match.group(2)] if match.group(2) else []
            current = key

        elif current is not None and stripped:
            fields[current].append(stripped)

    parsed = {k: " ".join(v).strip() for k, v in fields.items() if v}

    if "symptoms" not in parsed and "root_cause" not in parsed:
        return None

    return parsed


def parse_memory(memory):
    """
    Parse one 'historical_memories' entry from the backend.

    Format produced by the backend:

        Historical incident: INC-002 [SAME-SERVICE | memory service: X]
        - snippet
        - snippet

    Older backends omit the bracketed label, in which case `label` is
    None. Nothing is guessed: a missing label or service stays None.
    """
    lines = (memory or "").splitlines()

    heading = None
    incident_id = None
    label = None
    service = None
    identified = False

    if lines:
        match = _MEMORY_HEADING.match(lines[0].strip())

        if match:
            heading = lines[0].strip()
            incident_id = (match.group("id") or "").upper() or None
            label = (match.group("label") or "").upper() or None
            service = (match.group("service") or "").strip() or None
            identified = incident_id is not None

            if service and service.lower() == "not identified":
                service = None

            lines = lines[1:]

    snippets = []

    for line in lines:
        if line.startswith("- "):
            snippets.append([line[2:]])
        elif snippets:
            snippets[-1].append(line)
        elif line.strip():
            snippets.append([line])

    cleaned = []

    for parts in snippets:
        body = "\n".join(parts).strip()

        if body:
            cleaned.append(body)

    return {
        "heading": heading,
        "incident_id": incident_id,
        "identified": identified,
        "label": label,
        "service": service,
        "snippets": cleaned,
        "records": [parse_record(s) for s in cleaned],
    }


def summarize_memories(parsed_memories):
    """Counts for the evidence summary strip, from parsed memories."""
    incidents = [m for m in parsed_memories if m["identified"]]

    def count(label):
        return sum(1 for m in incidents if m["label"] == label)

    return {
        "incidents": len(incidents),
        "same": count("SAME-SERVICE"),
        "cross": count("CROSS-SERVICE"),
        "unknown": count("SERVICE-UNKNOWN"),
        "unlabelled": sum(1 for m in incidents if not m["label"]),
        "unidentified_groups": len(parsed_memories) - len(incidents),
    }