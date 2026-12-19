import streamlit as st
from datetime import datetime

from ui import load_css, page_header
from api import get_incidents, get_incident


st.set_page_config(
    page_title="Root Cause Analysis",
    page_icon="🔬",
    layout="wide"
)

load_css()

page_header(
    "Root Cause Analysis",
    "Investigate incidents, identify possible root causes, and document findings."
)


# ---------------------------------
# SESSION STORAGE
# ---------------------------------

if "rca_reports" not in st.session_state:
    st.session_state.rca_reports = []


# ---------------------------------
# FETCH INCIDENTS FROM BACKEND
# ---------------------------------

st.markdown("### 01 · Select Incident")

with st.spinner("Fetching incidents from backend..."):

    incidents = get_incidents()


if isinstance(incidents, dict) and "error" in incidents:

    st.error(f"Backend connection error: {incidents['error']}")
    st.stop()


if isinstance(incidents, dict):

    incidents = incidents.get(
        "incidents",
        incidents.get("data", [])
    )


if not incidents:

    st.info("No incidents available. Submit an incident first.")
    st.stop()


incident_options = [
    item for item in incidents
    if item.get("id", item.get("ID")) is not None
]


if not incident_options:

    st.warning("No valid incident IDs found.")
    st.stop()


selected_incident = st.selectbox(
    "Choose an incident",
    incident_options,
    format_func=lambda item: (
        f"ID: {item.get('id', item.get('ID'))} | "
        f"{item.get('category', item.get('Type', 'Unknown'))}"
    )
)


# ---------------------------------
# FETCH SELECTED INCIDENT DETAILS
# ---------------------------------

incident_id = selected_incident.get(
    "id",
    selected_incident.get("ID")
)

with st.spinner("Loading incident details..."):

    incident = get_incident(incident_id)


if isinstance(incident, dict) and "error" in incident:

    st.error(f"Unable to fetch incident: {incident['error']}")
    st.stop()


category = incident.get(
    "category",
    incident.get("Type", "Unknown")
)

description = incident.get(
    "description",
    incident.get("Description", "Not available")
)

analysis = incident.get(
    "analysis",
    incident.get("Analysis", "No AI analysis available.")
)

created_at = incident.get(
    "created_at",
    "Not available"
)


# ---------------------------------
# INCIDENT INFORMATION
# ---------------------------------

st.divider()

st.markdown("### 02 · Incident Information")

col1, col2, col3 = st.columns(3)

col1.metric("Incident ID", incident_id)
col2.metric("Category", category)
col3.metric("Status", incident.get("status", "Open"))

st.write("**Incident Description:**")
st.info(description)

st.write("**Reported By:**", incident.get("reported_by", "Not provided"))

st.write("**Incident Source:**", incident.get("source", "Not provided"))

st.write("**Created At:**", created_at)


# ---------------------------------
# AI ANALYSIS
# ---------------------------------

st.divider()

st.markdown("### 03 · AI-Assisted Root Cause Investigation")

st.caption(
    "Review the AI-generated incident analysis and identify "
    "the most likely root cause using available evidence."
)

st.markdown("#### Existing AI Incident Analysis")

st.markdown(analysis)


# ---------------------------------
# ANALYST INVESTIGATION
# ---------------------------------

st.divider()

st.markdown("### 04 · Investigation Findings")

with st.form("rca_form"):

    severity = st.selectbox(
        "Incident Severity",
        ["Critical", "High", "Medium", "Low"]
    )

    affected_asset = st.text_input(
        "Affected System / Asset",
        placeholder="Example: Production Server"
    )

    evidence = st.text_area(
        "Evidence Collected",
        placeholder="Enter logs, alerts, error messages..."
    )

    suspected_cause = st.text_area(
        "Suspected Root Cause",
        placeholder="What do you think caused this incident?"
    )

    impact = st.text_area(
        "Business / System Impact",
        placeholder="Describe the impact..."
    )

    corrective_action = st.text_area(
        "Corrective Action",
        placeholder="Enter the action taken or recommended..."
    )

    submitted = st.form_submit_button(
        "Generate RCA Report",
        use_container_width=True
    )


# ---------------------------------
# GENERATE RCA REPORT
# ---------------------------------

if submitted:

    if not suspected_cause.strip():

        st.warning("Please enter the suspected root cause.")

    else:

        report = {
            "Incident ID": incident_id,
            "Category": category,
            "Severity": severity,
            "Affected Asset": affected_asset or "Not provided",
            "Incident Description": description,
            "AI Analysis": analysis,
            "Evidence": evidence or "Not provided",
            "Suspected Cause": suspected_cause,
            "Impact": impact or "Not provided",
            "Corrective Action": corrective_action or "Pending",
            "Created At": datetime.now().strftime("%Y-%m-%d %H:%M")
        }

        st.session_state.rca_reports.append(report)

        st.success("RCA Report generated successfully!")

        st.markdown("### Root Cause Analysis Report")

        c1, c2, c3 = st.columns(3)

        c1.metric("Incident ID", incident_id)
        c2.metric("Severity", severity)
        c3.metric("Category", category)

        st.markdown("#### Suspected Root Cause")

        st.info(suspected_cause)

        st.markdown("#### Evidence Collected")
        st.write(evidence or "Not provided")

        st.markdown("#### Business Impact")
        st.write(impact or "Not provided")

        st.markdown("#### Corrective Action")
        st.write(corrective_action or "Pending")

        st.caption(
            "The suspected root cause is an analyst assessment "
            "and has not been independently verified."
        )

        report_text = "\n\n".join(
            f"{key}:\n{value}"
            for key, value in report.items()
        )

        st.download_button(
            "Download RCA Report",
            data=report_text,
            file_name=f"RCA_{incident_id}.txt",
            mime="text/plain"
        )


# ---------------------------------
# PREVIOUS RCA REPORTS
# ---------------------------------

st.divider()

st.markdown("### 05 · Previous RCA Reports")

if st.session_state.rca_reports:

    for report in reversed(st.session_state.rca_reports):

        with st.expander(
            f"Incident {report['Incident ID']} · {report['Category']}"
        ):

            st.write("**Root Cause:**", report["Suspected Cause"])

            st.write("**Severity:**", report["Severity"])

            st.write("**Affected Asset:**", report["Affected Asset"])

            st.write("**Created At:**", report["Created At"])

else:

    st.info("No RCA reports created yet.")


st.caption(
    "SENTINEL | AI-Assisted Root Cause Investigation"
)