import streamlit as st

from ui import load_css, page_header
from api import get_incidents


st.set_page_config(
    page_title="Runbook Viewer",
    page_icon="📖",
    layout="wide"
)

load_css()

page_header(
    "Runbook Viewer",
    "Access incident-specific resolution procedures and operational guidelines."
)


# ---------------------------------
# HELPER FUNCTIONS
# ---------------------------------

def get_value(item, *keys, default="Not provided"):

    for key in keys:
        value = item.get(key)

        if value is not None and value != "":
            return value

    return default


def normalize_category(category):

    category = str(category).strip().lower()

    aliases = {
        "server failure": "Server Down",
        "database down": "Database Failure",
        "network down": "Network Failure"
    }

    return aliases.get(category, category.title())


# ---------------------------------
# RUNBOOK DATABASE
# ---------------------------------

runbooks = {

    "Server Down": {
        "title": "Production Server Recovery",
        "severity": "Critical",
        "description": "Procedure for investigating and recovering an unavailable production server.",
        "tools": [
            "Server monitoring dashboard",
            "System logs",
            "SSH access",
            "Network monitoring tools"
        ],
        "steps": [
            "Verify server availability using monitoring tools.",
            "Check CPU, memory and disk utilization.",
            "Review application and system logs.",
            "Check database and network connectivity.",
            "Identify the affected service or process.",
            "Follow the approved recovery procedure.",
            "Restart the affected service if authorized.",
            "Verify server availability and service health.",
            "Document the incident and recovery actions."
        ],
        "expected": "Production server becomes available and services operate normally."
    },

    "Malware": {
        "title": "Malware Incident Response",
        "severity": "Critical",
        "description": "Procedure for investigating and containing suspected malware infections.",
        "tools": [
            "Endpoint protection software",
            "Security logs",
            "Threat intelligence"
        ],
        "steps": [
            "Identify the potentially infected endpoint.",
            "Review endpoint security alerts.",
            "Follow organizational policy to isolate the affected device.",
            "Preserve relevant security evidence.",
            "Run an approved malware detection scan.",
            "Quarantine confirmed malicious files.",
            "Check other systems for possible infection.",
            "Document investigation findings."
        ],
        "expected": "Malware is contained and affected systems are safely recovered."
    },

    "Phishing": {
        "title": "Phishing Incident Response",
        "severity": "High",
        "description": "Procedure for investigating suspicious emails and preventing credential theft.",
        "tools": [
            "Email security gateway",
            "Email headers",
            "Security logs"
        ],
        "steps": [
            "Collect the suspicious email and its headers.",
            "Identify suspicious links and attachments.",
            "Check the sender and domain reputation.",
            "Determine whether users interacted with the email.",
            "Reset credentials if exposure is suspected.",
            "Block verified malicious indicators.",
            "Notify affected users and the security team.",
            "Document the investigation."
        ],
        "expected": "Phishing activity is contained and affected accounts are secured."
    },

    "Unauthorized Access": {
        "title": "Unauthorized Access Investigation",
        "severity": "High",
        "description": "Procedure for investigating suspicious account access.",
        "tools": [
            "Authentication logs",
            "Identity management system",
            "Security dashboard"
        ],
        "steps": [
            "Identify the affected user account.",
            "Review recent authentication activity.",
            "Check unusual login locations and devices.",
            "Verify whether unauthorized access occurred.",
            "Secure the affected account.",
            "Revoke suspicious active sessions.",
            "Review privilege changes and accessed resources.",
            "Document investigation findings."
        ],
        "expected": "Unauthorized access is contained and account security is restored."
    },

    "Brute Force": {
        "title": "Brute Force Attack Response",
        "severity": "High",
        "description": "Procedure for responding to repeated unauthorized login attempts.",
        "tools": [
            "Authentication logs",
            "Firewall",
            "Security monitoring tools"
        ],
        "steps": [
            "Review repeated authentication failures.",
            "Identify affected accounts and source addresses.",
            "Check whether any login attempt succeeded.",
            "Apply approved rate-limiting controls.",
            "Secure compromised accounts.",
            "Block verified malicious sources according to policy.",
            "Enable multi-factor authentication where available.",
            "Monitor authentication activity."
        ],
        "expected": "Repeated unauthorized login attempts are restricted."
    },

    "Database Failure": {
        "title": "Database Recovery Procedure",
        "severity": "Critical",
        "description": "Procedure for investigating database connectivity and availability problems.",
        "tools": [
            "Database monitoring dashboard",
            "Database logs",
            "Backup system"
        ],
        "steps": [
            "Verify database availability.",
            "Check database connection errors.",
            "Review database server logs.",
            "Check storage and resource utilization.",
            "Identify the source of the failure.",
            "Follow the approved recovery procedure.",
            "Verify database connectivity and data consistency.",
            "Document the recovery process."
        ],
        "expected": "Database connectivity is restored and data integrity is verified."
    },

    "Network Failure": {
        "title": "Network Troubleshooting Runbook",
        "severity": "High",
        "description": "Procedure for identifying and resolving network connectivity problems.",
        "tools": [
            "Network monitoring dashboard",
            "Ping",
            "Traceroute",
            "Network logs"
        ],
        "steps": [
            "Identify affected network devices and users.",
            "Check network device availability.",
            "Verify network connections.",
            "Test connectivity to affected systems.",
            "Review network device logs.",
            "Identify routing or configuration problems.",
            "Apply approved network corrections.",
            "Verify connectivity after recovery."
        ],
        "expected": "Network connectivity is restored for affected systems."
    },

    "Data Breach": {
        "title": "Data Breach Response",
        "severity": "Critical",
        "description": "Procedure for investigating and containing suspected data exposure.",
        "tools": [
            "Database audit logs",
            "Access control system",
            "Security monitoring tools"
        ],
        "steps": [
            "Identify potentially exposed information.",
            "Restrict unauthorized access.",
            "Preserve relevant audit logs.",
            "Determine the scope of exposure.",
            "Review affected accounts and permissions.",
            "Notify the appropriate security and privacy teams.",
            "Document investigation findings."
        ],
        "expected": "Exposure is contained and affected information is protected."
    },

    "Suspicious Activity": {
        "title": "Suspicious Activity Investigation",
        "severity": "Medium",
        "description": "Procedure for investigating unusual system or user activity.",
        "tools": [
            "System logs",
            "Authentication logs",
            "Security dashboard"
        ],
        "steps": [
            "Identify the suspicious activity.",
            "Review system and authentication logs.",
            "Identify affected users and devices.",
            "Compare activity with expected behavior.",
            "Preserve relevant evidence.",
            "Monitor affected systems.",
            "Escalate verified threats.",
            "Document investigation findings."
        ],
        "expected": "Suspicious activity is investigated and appropriate security controls are applied."
    },

    "Other": {
        "title": "General Incident Response",
        "severity": "Medium",
        "description": "General procedure for investigating and managing security incidents.",
        "tools": [
            "Security monitoring dashboard",
            "System logs",
            "Incident reporting system"
        ],
        "steps": [
            "Collect incident details.",
            "Identify affected systems and users.",
            "Review relevant security logs.",
            "Determine incident scope and impact.",
            "Preserve supporting evidence.",
            "Follow approved response procedures.",
            "Document investigation findings."
        ],
        "expected": "Incident is investigated, documented and appropriately resolved."
    }
}


# ---------------------------------
# FETCH BACKEND INCIDENTS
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


if not isinstance(incidents, list):
    incidents = []


if not incidents:

    st.info("No incidents available. Submit an incident first.")
    st.stop()


selected_incident = st.selectbox(
    "Choose an incident",

    incidents,

    format_func=lambda item: (
        f"ID: {get_value(item, 'id', 'ID')} | "
        f"{get_value(item, 'category', 'Category', 'Type', default='Unknown')}"
    )
)


# ---------------------------------
# INCIDENT DETAILS
# ---------------------------------

incident_id = get_value(
    selected_incident,
    "id",
    "ID"
)

category = get_value(
    selected_incident,
    "category",
    "Category",
    "Type",
    default="Other"
)

description = get_value(
    selected_incident,
    "description",
    "Description"
)

analysis = get_value(
    selected_incident,
    "analysis",
    "Analysis"
)

category = normalize_category(category)

if category not in runbooks:
    category = "Other"

runbook = runbooks[category]


# ---------------------------------
# INCIDENT OVERVIEW
# ---------------------------------

st.divider()

st.markdown("### 02 · Incident Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Incident ID", incident_id)

col2.metric("Category", category)

col3.metric(
    "Suggested Severity",
    runbook["severity"]
)

st.markdown("**Incident Description**")

st.info(description)

with st.expander("View Original AI Analysis"):
    st.markdown(analysis)


# ---------------------------------
# RUNBOOK OVERVIEW
# ---------------------------------

st.divider()

st.markdown("### 03 · Recommended Runbook")

st.markdown(f"#### {runbook['title']}")

st.write(runbook["description"])

st.markdown("**Required Tools**")

for tool in runbook["tools"]:
    st.markdown(f"- {tool}")


# ---------------------------------
# RESOLUTION CHECKLIST
# ---------------------------------

st.divider()

st.markdown("### 04 · Resolution Procedure")

st.caption(
    "Mark each action after it has been completed or verified by the response team."
)

completed_steps = 0

for index, step in enumerate(runbook["steps"], start=1):

    checked = st.checkbox(
        f"STEP {index:02d} | {step}",
        key=f"runbook_{incident_id}_{index}"
    )

    if checked:
        completed_steps += 1


total_steps = len(runbook["steps"])

remaining_steps = total_steps - completed_steps

progress = completed_steps / total_steps


# ---------------------------------
# PROCEDURE PROGRESS
# ---------------------------------

st.divider()

st.markdown("### 05 · Runbook Progress")

c1, c2, c3 = st.columns(3)

c1.metric("Total Steps", total_steps)

c2.metric("Completed Steps", completed_steps)

c3.metric("Remaining Steps", remaining_steps)

st.progress(progress)

st.caption(
    f"{int(progress * 100)}% of runbook steps completed."
)


# ---------------------------------
# EXPECTED OUTCOME
# ---------------------------------

st.divider()

st.markdown("### 06 · Expected Outcome")

st.success(runbook["expected"])


# ---------------------------------
# DOWNLOAD RUNBOOK
# ---------------------------------

runbook_text = f"""
SENTINEL - INCIDENT RESPONSE RUNBOOK

Incident ID: {incident_id}

Incident Category: {category}

Description:
{description}

Runbook Title:
{runbook['title']}

Severity:
{runbook['severity']}

Required Tools:
{chr(10).join(runbook['tools'])}

Resolution Procedure:
{chr(10).join(
    f"{i}. {step}"
    for i, step in enumerate(runbook['steps'], start=1)
)}

Progress:
{completed_steps}/{total_steps} steps completed.

Expected Outcome:
{runbook['expected']}
"""


st.download_button(
    "Download Incident Runbook",
    data=runbook_text,
    file_name=f"Runbook_{incident_id}.txt",
    mime="text/plain",
    use_container_width=True
)


# ---------------------------------
# FOOTER
# ---------------------------------

st.divider()

st.caption(
    "Note: These are illustrative runbooks. Validate every procedure "
    "against your organization's approved policies before performing actions."
)

st.caption(
    "SENTINEL | RUNBOOK VIEWER"
)