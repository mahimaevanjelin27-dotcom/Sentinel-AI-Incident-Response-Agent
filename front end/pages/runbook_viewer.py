import streamlit as st
from ui import load_css, page_header

st.set_page_config(
    page_title="Runbook Viewer",
    page_icon="📖",
    layout="wide"
)

load_css()

page_header(
    "Runbook Viewer",
    "Access step-by-step incident resolution procedures and operational guidelines."
)

runbooks = {
    "Server Failure": {
        "title": "Production Server Recovery",
        "severity": "Critical",
        "description": "Procedure for investigating and recovering an unavailable production server.",
        "tools": ["Server monitoring dashboard", "System logs", "SSH access"],
        "steps": [
            "Verify server availability using monitoring tools.",
            "Check CPU, memory, and disk utilization.",
            "Review system logs for errors or failures.",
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
        "tools": ["Endpoint protection software", "Security logs", "Threat intelligence"],
        "steps": [
            "Identify the potentially infected endpoint.",
            "Review endpoint security alerts.",
            "Follow organizational policy to isolate the affected device.",
            "Preserve relevant security evidence.",
            "Run an approved malware detection scan.",
            "Remove or quarantine confirmed malicious files.",
            "Check other systems for possible infection.",
            "Document findings and recovery actions."
        ],
        "expected": "Malware is contained and affected systems are safely recovered."
    },

    "Phishing": {
        "title": "Phishing Incident Response",
        "severity": "High",
        "description": "Procedure for investigating suspicious emails and preventing credential theft.",
        "tools": ["Email security gateway", "Email headers", "Security logs"],
        "steps": [
            "Collect the suspicious email and its headers.",
            "Identify suspicious links and attachments.",
            "Check the sender and domain reputation.",
            "Determine whether any user interacted with the email.",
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
        "tools": ["Authentication logs", "Identity management system", "Security dashboard"],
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
        "tools": ["Authentication logs", "Firewall", "Security monitoring tools"],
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
        "tools": ["Database monitoring dashboard", "Database logs", "Backup system"],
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
        "tools": ["Network monitoring dashboard", "Ping", "Traceroute", "Network logs"],
        "steps": [
            "Identify affected network devices and users.",
            "Check network device availability.",
            "Verify physical and wireless connections.",
            "Test connectivity to affected systems.",
            "Review network device logs.",
            "Identify routing or configuration problems.",
            "Apply approved network corrections.",
            "Verify connectivity after recovery."
        ],
        "expected": "Network connectivity is restored for affected systems."
    }
}

st.markdown("### 01 · Select incident category")

category = st.selectbox(
    "Choose an incident to view its runbook",
    list(runbooks.keys())
)

runbook = runbooks[category]

st.markdown("---")

st.markdown("### 02 · Runbook overview")

c1, c2 = st.columns(2)

with c1:
    st.markdown(f"#### {runbook['title']}")
    st.write(runbook["description"])

with c2:
    st.metric("Suggested severity", runbook["severity"])
    st.metric("Total procedure steps", len(runbook["steps"]))

st.markdown("### 03 · Required tools")

for tool in runbook["tools"]:
    st.markdown(f"- {tool}")

st.markdown("---")

st.markdown("### 04 · Resolution procedure")

st.caption("Follow your organization's approved incident response policies.")

for index, step in enumerate(runbook["steps"], start=1):

    st.checkbox(
        f"Step {index:02d}: {step}",
        key=f"runbook_{category}_{index}"
    )

st.markdown("---")

st.markdown("### 05 · Expected outcome")

st.success(runbook["expected"])

# Download runbook
runbook_text = f"""
INCIDENT RESPONSE RUNBOOK

Category: {category}
Title: {runbook['title']}
Severity: {runbook['severity']}

Description:
{runbook['description']}

Required Tools:
{chr(10).join(runbook['tools'])}

Resolution Procedure:
{chr(10).join(
    f"{i}. {step}"
    for i, step in enumerate(runbook['steps'], start=1)
)}

Expected Outcome:
{runbook['expected']}
"""

st.download_button(
    "Download Runbook",
    runbook_text,
    file_name=f"{category.replace(' ', '_')}_Runbook.txt",
    mime="text/plain",
    use_container_width=True
)

st.caption(
    "Note: These are illustrative runbooks. "
    "Validate procedures against your organization's approved policies "
    "before performing operational actions."
)