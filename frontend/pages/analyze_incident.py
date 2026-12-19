import re
from datetime import datetime

import streamlit as st

from api import submit_incident
from ui import load_css, page_header, section
from helpers import (
    parse_analysis_sections, parse_memory, summarize_memories,
    confidence_levels_mentioned, highlight_confidence,
)
from components import (
    section_header, label_pill, memory_snippet, record_rows,
    evidence_summary, evidence_legend, confidence_guide,
)

st.set_page_config(
    page_title="Incident Analysis",
    page_icon="🔍",
    layout="wide"
)

load_css()

page_header(
    "Incident Analysis",
    "Analyze security incidents using AI-powered incident response."
)


# ---------------------------------
# HELPERS
# ---------------------------------

NOT_AVAILABLE = "Not available"


def _text(value, default=NOT_AVAILABLE):
    """Return a clean display string, or a default for missing/empty values."""
    if value is None:
        return default

    text = str(value).strip()

    return text if text else default


def _escape_md(text):
    """Stop '$' from being rendered as LaTeX in Streamlit markdown."""
    return text.replace("$", "\\$")


def _format_date(value):
    """Format the backend timestamp (stored with datetime.utcnow())."""
    raw = _text(value)

    if raw == NOT_AVAILABLE:
        return raw

    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        return parsed.strftime("%d %b %Y, %H:%M:%S") + " UTC"
    except ValueError:
        return raw


def _is_memory_connected(result):
    status = _text(result.get("memory_status"), default="")
    return status.casefold() == "connected"


def _clean_memories(value):
    """
    Return historical memories as a list of non-empty strings.

    The backend returns a list of strings. Anything else (None, dicts,
    numbers, empty strings) is ignored instead of being displayed or guessed.
    """
    if isinstance(value, str):
        value = [value]

    if not isinstance(value, (list, tuple)):
        return []

    return [
        item.strip()
        for item in value
        if isinstance(item, str) and item.strip()
    ]


def _split_memory(memory_text, position):
    """
    Split a memory into (title, bullet_lines).

    The backend formats each memory as a heading line followed by
    '- snippet' lines. If there is no heading, a numbered label is used.
    """
    lines = [
        line.strip()
        for line in memory_text.splitlines()
        if line.strip()
    ]

    if lines and lines[0].lower().startswith("historical"):
        title = lines[0]
        body = lines[1:]
    else:
        title = f"Retrieved memory {position}"
        body = lines

    bullets = []

    for line in body:
        snippet = line[1:].strip() if line.startswith("-") else line

        if snippet:
            bullets.append(snippet)

    return title, bullets


def _safe_file_part(value):
    """Keep only characters that are safe in a file name."""
    cleaned = re.sub(r"[^A-Za-z0-9_-]", "", _text(value, default=""))
    return cleaned or "unknown"


def _build_report(result):
    return f"""
INCIDENT RESPONSE REPORT

Incident ID: {_text(result.get('id'))}
Category: {_text(result.get('category'))}
Source: {_text(result.get('source'), default='Not provided')}
Reported By: {_text(result.get('reported_by'), default='Not provided')}
Date: {_text(result.get('created_at'))}

Description:
{_text(result.get('description'))}

AI Analysis:
{_text(result.get('analysis'))}
"""


# ---------------------------------
# SESSION STATE
# ---------------------------------

# Latest successful analysis, kept so the result survives Streamlit reruns
# (for example the rerun triggered by clicking the download button).
RESULT_KEY = "latest_incident_result"

# Only these response fields are stored. 'memory_error' (raw backend error
# text) is deliberately left out; it is never displayed or needed.
STORED_FIELDS = (
    "id",
    "category",
    "source",
    "reported_by",
    "description",
    "analysis",
    "severity",
    "status",
    "created_at",
    "memory_status",
    "historical_memories",
)


def _sanitized_copy(result):
    """Copy of the backend response limited to the fields the page uses."""
    stored = {
        field: result[field]
        for field in STORED_FIELDS
        if field in result
    }

    if "historical_memories" in stored:
        stored["historical_memories"] = _clean_memories(
            stored["historical_memories"]
        )

    return stored


# ---------------------------------
# RESULT SECTIONS
# ---------------------------------

def render_incident_details(result):
    section("Incident details", "The incident record returned by the backend.", "02")

    id_col, status_col, severity_col = st.columns(3)

    with id_col:
        st.metric("Incident ID", _text(result.get("id")))

    with status_col:
        st.metric("Status", _text(result.get("status")))

    with severity_col:
        st.metric("Severity", _text(result.get("severity")))

    info_col1, info_col2 = st.columns(2)

    with info_col1:
        st.write("**Category:**", _text(result.get("category")))
        st.write(
            "**Source:**",
            _text(result.get("source"), default="Not provided")
        )

    with info_col2:
        st.write(
            "**Reported By:**",
            _text(result.get("reported_by"), default="Not provided")
        )
        st.write("**Date:**", _format_date(result.get("created_at")))

    with st.expander("Incident Description", expanded=True):
        st.write(_text(result.get("description")))


def render_memory_status(result):
    section("Hindsight memory", "Historical context used to inform this analysis.", "03")

    if _is_memory_connected(result):
        st.success("Hindsight Memory: Connected")
    else:
        st.warning(
            "Hindsight Memory: Unavailable — "
            "analysis completed using fallback AI."
        )

        # The raw memory_error is deliberately not displayed.
        st.caption(
            "Technical details are not shown here. "
            "Check the backend if this keeps happening."
        )

    st.caption(
        "Hindsight is used only to inform this analysis. "
        "This incident is not saved to Hindsight memory by the analysis."
    )


def render_analysis(result):
    section("AI incident analysis", "Review findings, recommendations and uncertainty.", "04")
    analysis = _text(result.get("analysis"))
    parsed = parse_analysis_sections(analysis)

    if not parsed:
        st.markdown(highlight_confidence(analysis), unsafe_allow_html=True)
        return

    if parsed.get("preamble"):
        st.markdown(highlight_confidence(parsed["preamble"]), unsafe_allow_html=True)

    for key, heading, body in parsed["sections"]:
        tag = {
            "summary": "OVERVIEW",
            "causes": "ASSESSMENT",
            "history": "EVIDENCE",
            "steps": "NEXT STEPS",
            "confidence": "UNCERTAINTY",
        }.get(key, "ANALYSIS")
        st.markdown(section_header(heading.title(), tag, key), unsafe_allow_html=True)
        if body:
            st.markdown(highlight_confidence(body), unsafe_allow_html=True)
        else:
            st.caption("No content was returned for this section.")

    st.markdown(
        confidence_guide(confidence_levels_mentioned(analysis)),
        unsafe_allow_html=True,
    )


def render_historical_incidents(result):
    section("Relevant historical evidence", "Past incidents are context, not proof of the current cause.", "05")
    memories = _clean_memories(result.get("historical_memories"))

    if not memories:
        if _is_memory_connected(result):
            st.info("No relevant historical memories were retrieved for this incident.")
        else:
            st.info("Historical evidence is unavailable because Hindsight could not be used.")
        return

    parsed = [parse_memory(item) for item in memories]
    summary = summarize_memories(parsed)
    st.markdown(evidence_summary(summary), unsafe_allow_html=True)
    st.markdown(evidence_legend(), unsafe_allow_html=True)

    for position, memory in enumerate(parsed, start=1):
        title = memory.get("heading") or f"Retrieved memory {position}"
        with st.expander(title, expanded=(position == 1 or len(parsed) <= 2)):
            if memory.get("label"):
                st.markdown(label_pill(memory["label"]), unsafe_allow_html=True)
            if memory.get("service"):
                st.caption(f"Service recorded in memory: {memory['service']}")

            records = [record for record in memory.get("records", []) if record]
            if records:
                for record in records:
                    st.markdown(record_rows(record), unsafe_allow_html=True)
            else:
                for snippet in memory.get("snippets", []):
                    st.markdown(memory_snippet(snippet), unsafe_allow_html=True)


def render_report_download(result):
    st.download_button(
        "📥 Download Incident Report",
        data=_build_report(result),
        file_name=f"incident_report_{_safe_file_part(result.get('id'))}.txt",
        mime="text/plain"
    )


def render_analysis_result(result, show_success=False):
    # The success banner is only shown for a submission that just succeeded,
    # never when re-displaying a stored result.
    if show_success:
        st.success("Incident analyzed successfully!")

    st.divider()
    render_incident_details(result)

    st.divider()
    render_memory_status(result)

    st.divider()
    render_analysis(result)

    st.divider()
    render_historical_incidents(result)

    st.divider()
    render_report_download(result)


# ---------------------------------
# INCIDENT FORM
# ---------------------------------

section("Submit an incident", "Provide the details Sentinel needs to begin analysis.", "01")

with st.form("incident_form"):

    category = st.selectbox(
        "Incident Category",
        [
            "Phishing",
            "Malware",
            "Unauthorized Access",
            "Brute Force",
            "Data Breach",
            "Suspicious Activity",
            "Server Down",
            "Other"
        ]
    )

    source = st.text_input(
        "Incident Source",
        placeholder="Example: Monitoring System"
    )

    reported_by = st.text_input(
        "Reported By",
        placeholder="Enter your name or role"
    )

    description = st.text_area(
        "Incident Description",
        placeholder="Describe what happened..."
    )

    submitted = st.form_submit_button(
        "Analyze Incident",
        use_container_width=True
    )


# ---------------------------------
# SUBMISSION
# ---------------------------------

just_succeeded = False
submission_failed = False

if submitted:

    if not description.strip():
        st.warning("Please enter an incident description.")

    else:

        result = None
        call_raised = False

        with st.spinner("AI is analyzing the incident..."):

            try:
                result = submit_incident(
                    category,
                    source,
                    reported_by,
                    description
                )
            except Exception:
                # Raw exception text is intentionally not shown to the user.
                call_raised = True

        if call_raised:
            submission_failed = True
            st.error(
                "Unable to analyze incident. "
                "Please check backend connection."
            )

        elif result is None:
            # submit_incident() has already shown one safe error message.
            submission_failed = True

        # A successful analysis must be a dict that contains analysis text.
        elif isinstance(result, dict) and _text(
            result.get("analysis"), default=""
        ):
            # Only a successful result replaces the stored one.
            st.session_state[RESULT_KEY] = _sanitized_copy(result)
            just_succeeded = True

        else:
            submission_failed = True
            st.error(
                "The backend responded, but the analysis result was "
                "incomplete. Please try again."
            )


# ---------------------------------
# RESULT DISPLAY (from session state, so it survives reruns)
# ---------------------------------

stored_result = st.session_state.get(RESULT_KEY)

if isinstance(stored_result, dict):

    if submission_failed:
        st.info(
            "The latest submission failed. "
            "Showing the most recent successful analysis below."
        )

    render_analysis_result(stored_result, show_success=just_succeeded)
