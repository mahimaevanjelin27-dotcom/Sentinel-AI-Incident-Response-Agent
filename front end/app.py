import streamlit as st
import pandas as pd
from pathlib import Path

from ui import load_css, page_header
from api import get_incidents


# ---------------------------------
# PAGE FILE PATHS
# ---------------------------------

PROJECT_DIR = Path(__file__).resolve().parent

RUNBOOK_PAGE = "pages/runbook_viewer.py"

if not (PROJECT_DIR / RUNBOOK_PAGE).is_file():
    RUNBOOK_PAGE = "pages/runbook_veiwer.py"


# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="Sentinel | Security Operations",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_css()


# ---------------------------------
# SESSION STATE
# ---------------------------------

if "incident_history" not in st.session_state:
    st.session_state.incident_history = []


# ---------------------------------
# CUSTOM DASHBOARD CSS
# ---------------------------------

st.markdown("""
<style>

.dashboard-status {
    background: #0d1b2d;
    border: 1px solid #1e3853;
    border-radius: 10px;
    padding: 12px 18px;
    margin-bottom: 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.status-online {
    color: #36d6a0;
    font-weight: 700;
    font-size: 13px;
}

.dashboard-subtitle {
    color: #91a8bf;
    font-size: 13px;
}

.quick-card {
    background: linear-gradient(145deg, #10243a, #0b192a);
    border: 1px solid #1e3853;
    border-radius: 14px;
    padding: 20px;
    min-height: 150px;
    margin-bottom: 12px;
}

.quick-card h4 {
    color: #52c6ff;
    font-size: 16px;
    margin-bottom: 10px;
}

.quick-card p {
    color: #a9bfd4;
    font-size: 13px;
    line-height: 1.6;
}

.section-heading {
    color: #52c6ff;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 1.5px;
    margin: 25px 0 12px;
    text-transform: uppercase;
}

</style>
""", unsafe_allow_html=True)


# ---------------------------------
# HEADER
# ---------------------------------

page_header(
    "Security Operations Center",
    "Monitor threats, investigate incidents, and coordinate security responses.",
    "SENTINEL · THREAT MONITORING PLATFORM"
)


st.markdown("""
<div class="dashboard-status">
    <span class="status-online">● SYSTEM ONLINE</span>
    <span class="dashboard-subtitle">
        Incident Monitoring Workspace
    </span>
</div>
""", unsafe_allow_html=True)


# ---------------------------------
# INCIDENT DATA
# ---------------------------------

# ---------------------------------
# INCIDENT DATA FROM BACKEND
# ---------------------------------

records = get_incidents()

backend_error = False

if isinstance(records, dict) and "error" in records:

    backend_error = True

    st.error(
        f"Unable to fetch incidents from backend: {records['error']}"
    )

    records = []

if not isinstance(records, list):
    records = []

df = pd.DataFrame(records)

if not df.empty:

    df.rename(
        columns={
            "id": "ID",
            "category": "Type",
            "created_at": "Date"
        },
        inplace=True
    )

    if "Severity" not in df.columns:
        df["Severity"] = "Not assessed"

    if "Status" not in df.columns:
        df["Status"] = "Open"

    if "Description" not in df.columns:
        df["Description"] = ""

else:

    df = pd.DataFrame(
        columns=[
            "ID",
            "Type",
            "Severity",
            "Status",
            "Description"
        ]
    )

demo_mode = False


# ---------------------------------
# DASHBOARD METRICS
# ---------------------------------

st.markdown(
    '<div class="section-heading">01 / Security Overview</div>',
    unsafe_allow_html=True
)

total = len(df)

open_count = int(
    df["Status"]
    .astype(str)
    .str.lower()
    .eq("open")
    .sum()
)

critical_count = int(
    df["Severity"]
    .astype(str)
    .str.lower()
    .eq("critical")
    .sum()
)

resolved_count = int(
    df["Status"]
    .astype(str)
    .str.lower()
    .eq("resolved")
    .sum()
)


c1, c2, c3, c4 = st.columns(4)

with c1:
    st.metric("Total Incidents", total)

with c2:
    st.metric("Open Incidents", open_count)

with c3:
    st.metric("Critical Threats", critical_count)

with c4:
    st.metric("Resolved Incidents", resolved_count)


# ---------------------------------
# INCIDENT TABLE
# ---------------------------------

st.markdown(
    '<div class="section-heading">02 / Recent Security Incidents</div>',
    unsafe_allow_html=True
)

left, right = st.columns([1.5, 1])


with left:

    st.markdown("### Incident Activity")

    display_columns = [
        "ID",
        "Type",
        "Severity",
        "Status"
    ]

    st.dataframe(
        df[display_columns],
        use_container_width=True,
        hide_index=True
    )


with right:

    st.markdown("### Severity Distribution")

    severity_data = (
        df["Severity"]
        .value_counts()
        .rename_axis("Severity")
        .reset_index(name="Incidents")
    )

    st.bar_chart(
        severity_data,
        x="Severity",
        y="Incidents"
    )


# ---------------------------------
# INCIDENT STATUS
# ---------------------------------

st.markdown(
    '<div class="section-heading">03 / Incident Status</div>',
    unsafe_allow_html=True
)

status_data = (
    df["Status"]
    .value_counts()
    .rename_axis("Status")
    .reset_index(name="Incidents")
)

st.bar_chart(
    status_data,
    x="Status",
    y="Incidents"
)


# ---------------------------------
# OPERATIONS WORKSPACE
# ---------------------------------

st.markdown(
    '<div class="section-heading">04 / Operations Workspace</div>',
    unsafe_allow_html=True
)

a, b, c = st.columns(3)


with a:

    st.markdown("""
    <div class="quick-card">
        <h4>01 · Incident Analysis</h4>
        <p>
        Submit security incidents, examine threat details,
        and prepare incident reports.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.page_link(
        "pages/analyze_incident.py",
        label="Analyze Incident →"
    )


with b:

    st.markdown("""
    <div class="quick-card">
        <h4>02 · AI Recommendations</h4>
        <p>
        Explore recommended security actions and
        review similar incident examples.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.page_link(
        "pages/AI_recommendations.py",
        label="View Recommendations →"
    )


with c:

    st.markdown("""
    <div class="quick-card">
        <h4>03 · Automated Response</h4>
        <p>
        Review incident response plans and
        coordinate recommended actions.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.page_link(
        "pages/automated_response.py",
        label="Open Response Center →"
    )


# ---------------------------------
# ADDITIONAL INVESTIGATION TOOLS
# ---------------------------------

st.markdown(
    '<div class="section-heading">05 / Investigation Tools</div>',
    unsafe_allow_html=True
)

x, y, z, w = st.columns(4)


with x:

    st.page_link(
        "pages/rootcause_analysis.py",
        label="Root Cause Analysis"
    )


with y:

    st.page_link(
        "pages/post_mortem.py",
        label="Post-Mortem Analysis"
    )


with z:

    if (PROJECT_DIR / RUNBOOK_PAGE).is_file():

        st.page_link(
            RUNBOOK_PAGE,
            label="Runbook Viewer"
        )

    else:

        st.error("Runbook page file not found.")


with w:

    st.page_link(
        "pages/incident_history.py",
        label="Incident History"
    )


# ---------------------------------
# FOOTER
# ---------------------------------

if backend_error:

    st.warning("Backend data is currently unavailable.")

elif df.empty:

    st.info("No incidents recorded in the backend database yet.")

else:

    st.success(
        "Dashboard is displaying actual incidents from the backend database."
    )