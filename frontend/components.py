"""
Pure HTML builders for the Sentinel design system.

No Streamlit import: every function returns a string that ui.py renders
with st.markdown(..., unsafe_allow_html=True). All dynamic text is
escaped here, so callers pass raw values.

The output is collapsed onto a single line without blank lines or
indentation, because Markdown treats indented or blank-line-separated
HTML as code.
"""

import re
from html import escape

from helpers import (
    format_date,
    truncate,
    text as clean_text,
)

ICONS = {
    "dashboard": "\U0001F4CA",
    "analysis": "\U0001F50D",
    "recommend": "\U0001F9E0",
    "response": "\u2699\uFE0F",
    "rca": "\U0001F52C",
    "postmortem": "\U0001F4DD",
    "runbook": "\U0001F4D6",
    "history": "\U0001F4CB",
    "total": "\U0001F4C1",
    "open": "\U0001F7E6",
    "critical": "\U0001F6A8",
    "resolved": "\u2705",
}


def esc(value):
    return escape(str(value), quote=True)


def esc_ml(value):
    """Escape, keeping the line breaks of multi-line user text."""
    return esc(value).replace("\r\n", "\n").replace("\n", "<br>")


def html(markup):
    """Collapse whitespace between tags so Markdown keeps it as HTML."""
    return re.sub(r">\s+<", "><", markup).strip().replace("\n", " ")


# ---------------------------------------------------------------------
# Pills and badges
# ---------------------------------------------------------------------

_SEVERITY_KIND = {
    "critical": "danger",
    "high": "orange",
    "medium": "warn",
    "low": "ok",
}

_STATUS_KIND = {
    "open": "info",
    "investigating": "warn",
    "resolved": "ok",
}

_LABEL_KIND = {
    "SAME-SERVICE": "same",
    "CROSS-SERVICE": "cross",
    "SERVICE-UNKNOWN": "unknown",
}


def pill(label, kind="neutral", dot=True):
    marker = '<span class="sx-dot"></span>' if dot else ""
    return html(
        f'<span class="sx-pill sx-pill-{kind}">{marker}{esc(label)}</span>'
    )


def severity_pill(severity):
    value = clean_text(severity, default="Not assessed")
    return pill(value, _SEVERITY_KIND.get(value.casefold(), "neutral"))


def status_pill(status):
    value = clean_text(status, default="Open")
    return pill(value, _STATUS_KIND.get(value.casefold(), "neutral"))


def label_pill(label):
    """SAME-SERVICE / CROSS-SERVICE / SERVICE-UNKNOWN evidence label."""
    if not label:
        return pill("NO SERVICE LABEL", "neutral")

    return pill(label, _LABEL_KIND.get(label.upper(), "neutral"))


def chip(label, kind="neutral"):
    return html(f'<span class="sx-chip sx-chip-{kind}">{esc(label)}</span>')


def chips(labels, kind="neutral"):
    return html(
        '<div class="sx-chip-row">'
        + "".join(chip(label, kind) for label in labels)
        + "</div>"
    )


# ---------------------------------------------------------------------
# Layout blocks
# ---------------------------------------------------------------------

def hero(title, subtitle, kicker, right_html=""):
    return html(f"""
    <div class="sx-hero">
      <div class="sx-hero-main">
        <div class="sx-kicker">{esc(kicker)}</div>
        <div class="sx-hero-title">{esc(title)}</div>
        <p class="sx-hero-sub">{esc(subtitle)}</p>
      </div>
      <div class="sx-hero-side">{right_html}</div>
    </div>
    """)


def section_title(title, caption="", step=""):
    number = f'<span class="sx-step">{esc(step)}</span>' if step else ""
    note = f'<div class="sx-section-note">{esc(caption)}</div>' if caption else ""

    return html(f"""
    <div class="sx-section">
      <div class="sx-section-title">{number}{esc(title)}</div>{note}
    </div>
    """)


def callout(kind, title, body=""):
    """kind: info | warn | danger | ok | neutral. Body is escaped text."""
    detail = f'<div class="sx-callout-body">{esc(body)}</div>' if body else ""

    return html(f"""
    <div class="sx-callout sx-callout-{kind}">
      <div class="sx-callout-title">{esc(title)}</div>{detail}
    </div>
    """)


def empty_state(icon, title, body):
    return html(f"""
    <div class="sx-empty">
      <div class="sx-empty-icon">{esc(icon)}</div>
      <div class="sx-empty-title">{esc(title)}</div>
      <div class="sx-empty-body">{esc(body)}</div>
    </div>
    """)


def kpi_card(label, value, note="", icon="", tone="neutral"):
    note_html = f'<div class="sx-kpi-note">{esc(note)}</div>' if note else ""
    icon_html = f'<div class="sx-kpi-icon">{esc(icon)}</div>' if icon else ""

    return html(f"""
    <div class="sx-kpi sx-kpi-{tone}">
      <div class="sx-kpi-top">
        <div class="sx-kpi-label">{esc(label)}</div>{icon_html}
      </div>
      <div class="sx-kpi-value">{esc(value)}</div>{note_html}
    </div>
    """)


def info_card(title, body, icon="", kind="neutral"):
    icon_html = f'<span class="sx-card-icon">{esc(icon)}</span>' if icon else ""

    return html(f"""
    <div class="sx-card sx-card-{kind}">
      <div class="sx-card-title">{icon_html}{esc(title)}</div>
      <div class="sx-card-body">{esc(body)}</div>
    </div>
    """)


def kv_grid(pairs):
    """Label/value grid. `pairs` is [(label, value)]; values are escaped."""
    cells = "".join(
        f'<div class="sx-kv"><div class="sx-kv-label">{esc(label)}</div>'
        f'<div class="sx-kv-value">{esc(value)}</div></div>'
        for label, value in pairs
    )

    return html(f'<div class="sx-kv-grid">{cells}</div>')


def text_block(label, body, kind="neutral"):
    """Labelled block of free text (description, impact, ...)."""
    return html(f"""
    <div class="sx-block sx-block-{kind}">
      <div class="sx-block-label">{esc(label)}</div>
      <div class="sx-block-body">{esc_ml(body)}</div>
    </div>
    """)


def incident_strip(incident_id, category, severity, status, date_text,
                   extra_pills=()):
    """Header line for one incident: id, category and state pills."""
    pills = severity_pill(severity) + status_pill(status) + "".join(extra_pills)

    return html(f"""
    <div class="sx-strip">
      <div class="sx-strip-main">
        <span class="sx-strip-id">#{esc(incident_id)}</span>
        <span class="sx-strip-cat">{esc(category)}</span>
      </div>
      <div class="sx-strip-pills">{pills}</div>
      <div class="sx-strip-date">{esc(date_text)}</div>
    </div>
    """)


def section_header(title, tag, kind):
    """Header inside an analysis section card."""
    return html(f"""
    <div class="sx-sec-head sx-sec-{kind}">
      <span class="sx-sec-title">{esc(title)}</span>
      <span class="sx-sec-tag">{esc(tag)}</span>
    </div>
    """)


# ---------------------------------------------------------------------
# Charts and tables
# ---------------------------------------------------------------------

def bar_chart(rows, empty_text="No data yet."):
    """
    Horizontal bar chart. `rows` is [(label, count, kind)].
    Bar width is relative to the total so it reads as a share.
    """
    total = sum(count for _, count, _ in rows)

    if not rows or total == 0:
        return html(f'<div class="sx-chart-empty">{esc(empty_text)}</div>')

    body = []

    for label, count, kind in rows:
        share = count / total * 100
        body.append(f"""
        <div class="sx-bar-row">
          <div class="sx-bar-label">{esc(label)}</div>
          <div class="sx-bar-track">
            <div class="sx-bar-fill sx-fill-{kind}" style="width:{share:.1f}%"></div>
          </div>
          <div class="sx-bar-value">{count}<span>{share:.0f}%</span></div>
        </div>
        """)

    return html('<div class="sx-bars">' + "".join(body) + "</div>")


def severity_kind(severity):
    return _SEVERITY_KIND.get(clean_text(severity, "").casefold(), "neutral")


def status_kind(status):
    return _STATUS_KIND.get(clean_text(status, "").casefold(), "neutral")


def incidents_table(incidents, empty_text="No incidents recorded."):
    """
    Compact table of normalised incidents (see helpers.normalize_incident).
    Wrapped so it scrolls sideways on narrow screens.
    """
    if not incidents:
        return html(f'<div class="sx-chart-empty">{esc(empty_text)}</div>')

    rows = []

    for item in incidents:
        rows.append(f"""
        <tr>
          <td class="sx-td-id">#{esc(item['id'])}</td>
          <td>{esc(item['category'])}</td>
          <td>{severity_pill(item['severity'])}</td>
          <td>{status_pill(item['status'])}</td>
          <td class="sx-td-desc">{esc(truncate(item['description'], 80))}</td>
          <td class="sx-td-date">{esc(format_date(item['created_at']))}</td>
        </tr>
        """)

    return html(f"""
    <div class="sx-table-wrap">
      <table class="sx-table">
        <thead><tr>
          <th>ID</th><th>Category</th><th>Severity</th><th>Status</th>
          <th>Description</th><th>Reported</th>
        </tr></thead>
        <tbody>{"".join(rows)}</tbody>
      </table>
    </div>
    """)


# ---------------------------------------------------------------------
# Evidence and confidence
# ---------------------------------------------------------------------

LABEL_EXPLANATIONS = {
    "SAME-SERVICE": (
        "Same service as this incident. The most relevant history, "
        "but still a past pattern rather than proof of the current cause."
    ),
    "CROSS-SERVICE": (
        "A different service. Treat as a possible technical comparison, "
        "not direct proof of this incident's root cause."
    ),
    "SERVICE-UNKNOWN": (
        "The service could not be identified, so its relevance is "
        "unverified."
    ),
}


def evidence_legend():
    items = "".join(
        f'<div class="sx-legend-item">{label_pill(label)}'
        f'<span>{esc(LABEL_EXPLANATIONS[label])}</span></div>'
        for label in ("SAME-SERVICE", "CROSS-SERVICE", "SERVICE-UNKNOWN")
    )

    return html(f'<div class="sx-legend">{items}</div>')


def evidence_summary(summary):
    """Count strip from helpers.summarize_memories()."""
    parts = [
        pill(f"{summary['same']} same-service", "same"),
        pill(f"{summary['cross']} cross-service", "cross"),
        pill(f"{summary['unknown']} service unknown", "unknown"),
    ]

    if summary["unlabelled"]:
        parts.append(pill(f"{summary['unlabelled']} unlabelled", "neutral"))

    if summary["unidentified_groups"]:
        parts.append(
            pill(
                f"{summary['unidentified_groups']} without incident ID",
                "neutral",
            )
        )

    headline = (
        f"{summary['incidents']} historical "
        f"{'incident' if summary['incidents'] == 1 else 'incidents'}"
    )

    return html(
        f'<div class="sx-evsum"><span class="sx-evsum-count">'
        f"{esc(headline)}</span>{''.join(parts)}</div>"
    )


def record_rows(record):
    """Fields of a parsed confirmed-incident record."""
    rows = [
        ("Symptoms", record.get("symptoms")),
        ("Confirmed root cause", record.get("root_cause")),
        ("Resolution applied", record.get("resolution")),
        ("Verified outcome", record.get("outcome")),
        ("Confirmation", record.get("confirmation")),
    ]

    body = "".join(
        f'<div class="sx-rec-row"><div class="sx-rec-label">{esc(label)}'
        f'</div><div class="sx-rec-value">{esc_ml(value)}</div></div>'
        for label, value in rows
        if value
    )

    return html(f'<div class="sx-rec">{body}</div>')


def memory_snippet(snippet):
    """A free-text memory snippet."""
    return html(f'<div class="sx-snippet">{esc_ml(snippet)}</div>')


CONFIDENCE_GUIDE = [
    ("high", "High",
     "Strong direct evidence from this incident, such as diagnostic "
     "findings or a confirmed root cause."),
    ("medium", "Medium",
     "Evidence is suggestive but not verified."),
    ("low", "Low",
     "Evidence is weak or incomplete, or comes mostly from other "
     "services."),
]


def confidence_guide(found_levels=()):
    """Plain-language key for the three confidence levels."""
    items = []

    for level, name, meaning in CONFIDENCE_GUIDE:
        stated = (
            ' <span class="sx-stated">stated in this analysis</span>'
            if name in found_levels else ""
        )
        items.append(
            f'<div class="sx-guide-item">'
            f'<span class="sx-conf sx-conf-{level}">{name}</span>'
            f"<span>{esc(meaning)}{stated}</span></div>"
        )

    return html(
        '<div class="sx-guide"><div class="sx-guide-title">'
        "How to read confidence</div>"
        + "".join(items)
        + '<div class="sx-guide-foot">Historical similarity alone does not '
        "justify High confidence. Sentinel reports qualitative levels "
        "only, never percentages.</div></div>"
    )


# ---------------------------------------------------------------------
# Documents (reports)
# ---------------------------------------------------------------------

def report_header(kicker, title, meta_pairs, banner_kind="", banner=""):
    banner_html = (
        f'<div class="sx-report-banner sx-report-banner-{banner_kind}">'
        f"{esc(banner)}</div>" if banner else ""
    )

    meta = "".join(
        f'<div class="sx-kv"><div class="sx-kv-label">{esc(label)}</div>'
        f'<div class="sx-kv-value">{esc(value)}</div></div>'
        for label, value in meta_pairs
    )

    return html(f"""
    <div class="sx-report">
      <div class="sx-kicker">{esc(kicker)}</div>
      <div class="sx-report-title">{esc(title)}</div>
      {banner_html}
      <div class="sx-kv-grid">{meta}</div>
    </div>
    """)


def report_section(heading, body):
    return html(f"""
    <div class="sx-report-sec">
      <div class="sx-report-sec-title">{esc(heading)}</div>
      <div class="sx-report-sec-body">{esc_ml(body)}</div>
    </div>
    """)


def checklist_item(number, action, state):
    """Recommended action row. state: 'todo' | 'done'."""
    tag = (
        pill("Marked complete by analyst", "ok")
        if state == "done" else pill("Recommended", "neutral")
    )

    return html(f"""
    <div class="sx-action sx-action-{state}">
      <div class="sx-action-num">{number:02d}</div>
      <div class="sx-action-text">{esc(action)}</div>
      <div class="sx-action-tag">{tag}</div>
    </div>
    """)


def progress_bar(done, total, label):
    percent = (done / total * 100) if total else 0

    return html(f"""
    <div class="sx-progress">
      <div class="sx-progress-top">
        <span>{esc(label)}</span><span>{done} / {total}</span>
      </div>
      <div class="sx-bar-track">
        <div class="sx-bar-fill sx-fill-info" style="width:{percent:.0f}%"></div>
      </div>
    </div>
    """)