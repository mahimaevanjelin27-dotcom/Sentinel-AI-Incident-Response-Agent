import streamlit as st

from ui import load_css, page_header
from api import get_incidents


st.set_page_config(
    page_title="Response Coordination",
    page_icon="⚙️",
    layout="wide"
)

load_css()

page_header(
    "Response Coordination",
    "Prepare response plans, track checklist progress and coordinate security actions."
)


# ---------------------------------
# RESPONSE ACTIONS
# ---------------------------------

response_actions = {

    "Phishing": [
        "Preserve the suspicious email and its headers.",
        "Identify malicious links and attachments.",
        "Block confirmed malicious indicators.",
        "Reset credentials if exposed.",
        "Enable multi-factor authentication."
    ],

    "Malware": [
        "Identify the potentially infected endpoint.",
        "Follow organizational policy to isolate the affected device.",
        "Preserve investigation evidence.",
        "Run an approved endpoint scan.",
        "Review system logs."
    ],

    "Unauthorized Access": [
        "Identify the affected user account.",
        "Secure the affected account.",
        "Review login history.",
        "Revoke suspicious sessions.",
        "Reset credentials if compromise is confirmed."
    ],

    "Brute Force": [
        "Review failed login attempts.",
        "Identify affected accounts and source addresses.",
        "Apply account lockout or rate limiting.",
        "Block verified malicious sources.",
        "Review account integrity."
    ],

    "Data Breach": [
        "Restrict access to exposed data.",
        "Preserve relevant evidence.",
        "Identify affected information.",
        "Review audit logs.",
        "Notify the appropriate security team."
    ],

    "Suspicious Activity": [
        "Review system logs.",
        "Monitor affected assets.",
        "Validate activity with the asset owner.",
        "Preserve relevant evidence.",
        "Escalate confirmed threats."
    ],

    "Server Down": [
        "Verify server availability and outage scope.",
        "Check CPU, memory and disk utilization.",
        "Review application and system logs.",
        "Check database and network connectivity.",
        "Identify the affected service or process.",
        "Follow the approved recovery procedure.",
        "Verify server health after recovery."
    ],

    "Database Failure": [
        "Verify database server availability.",
        "Review database error logs.",
        "Check storage and resource utilization.",
        "Investigate connection failures.",
        "Verify backup availability.",
        "Follow the approved database recovery procedure.",
        "Verify data consistency after recovery."
    ],

    "Network Failure": [
        "Identify affected network devices.",
        "Verify network connectivity.",
        "Review network device logs.",
        "Check routing and firewall configurations.",
        "Identify connectivity failures.",
        "Apply approved network corrections.",
        "Verify connectivity after recovery."
    ],

    "Other": [
        "Collect incident details and supporting evidence.",
        "Identify affected systems and users.",
        "Review relevant security logs.",
        "Determine the potential impact.",
        "Escalate the incident when required.",
        "Document investigation findings."
    ]
}


# ---------------------------------
# HELPER FUNCTIONS
# ---------------------------------

def get_value(item, *keys, default="Not provided"):

    for key in keys:

        value = item.get(key)

        if value is not None and value != "":
            return value

    return default


def get_category_actions(category):

    category = str(category).strip()

    aliases = {
        "Server Failure": "Server Down",
        "Database Down": "Database Failure",
        "Network Down": "Network Failure"
    }

    category = aliases.get(category, category)

    return category if category in response_actions else "Other"


# ---------------------------------
# FETCH INCIDENTS
# ---------------------------------

st.markdown("### 01 · Incident Configuration")

with st.spinner("Loading incidents from backend..."):

    incidents = get_incidents()


if isinstance(incidents, dict) and "error" in incidents:

    st.error(
        f"Backend connection error: {incidents['error']}"
    )

    st.stop()


if isinstance(incidents, dict):

    incidents = incidents.get(
        "incidents",
        incidents.get("data", [])
    )


if not isinstance(incidents, list):
    incidents = []


incidents = [
    item for item in incidents
    if isinstance(item, dict)
    and get_value(item, "id", "ID", default=None) is not None
]


if not incidents:

    st.info(
        "No incidents available. Submit an incident through Incident Analysis first."
    )

    st.stop()


# ---------------------------------
# SELECT INCIDENT
# ---------------------------------

selected_incident = st.selectbox(
    "Select an incident",

    incidents,

    format_func=lambda item: (
        f"ID: {get_value(item, 'id', 'ID')} | "
        f"{get_value(item, 'category', 'Category', 'Type', default='Unknown')}"
    )
)


incident_id = get_value(
    selected_incident,
    "id",
    "ID"
)

incident_category = get_value(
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

created_at = get_value(
    selected_incident,
    "created_at",
    "Date"
)

category = get_category_actions(incident_category)

actions = response_actions[category]


# ---------------------------------
# INCIDENT SUMMARY
# ---------------------------------

st.divider()

st.markdown("### 02 · Incident Summary")

col1, col2, col3 = st.columns(3)

col1.metric("Incident ID", incident_id)

col2.metric("Category", incident_category)

col3.metric(
    "Status",
    get_value(selected_incident, "status", "Status", default="Open")
)

st.write("**Incident Description:**")

st.info(description)

st.write("**Created At:**", created_at)


# ---------------------------------
# RESPONSE CHECKLIST
# ---------------------------------

st.divider()

st.markdown("### 03 · Response Action Checklist")

st.caption(
    "Mark an action after it has been completed or verified by the response team."
)

selected = []

for index, action in enumerate(actions, start=1):

    completed = st.checkbox(
        f"STEP {index:02d} | {action}",
        key=f"response_{incident_id}_{index}"
    )

    if completed:
        selected.append(action)


# ---------------------------------
# RESPONSE PROGRESS
# ---------------------------------

total = len(actions)

completed = len(selected)

remaining = total - completed

progress = completed / total if total else 0


st.divider()

st.markdown("### 04 · Response Progress")

col1, col2, col3 = st.columns(3)

col1.metric("Total Actions", total)

col2.metric("Completed Actions", completed)

col3.metric("Remaining Actions", remaining)

st.progress(progress)

st.caption(
    f"{int(progress * 100)}% of response actions completed or selected."
)


# ---------------------------------
# CREATE RESPONSE PLAN
# ---------------------------------

st.divider()

st.markdown("### 05 · Prepare Response Plan")

if st.button(
    "Create Response Plan",
    use_container_width=True
):

    if not selected:

        st.warning(
            "Select at least one response action."
        )

    else:

        st.session_state.response_plan = {
            "incident_id": incident_id,
            "category": incident_category,
            "description": description,
            "actions": selected,
            "created_at": created_at
        }

        st.success(
            "Response plan prepared successfully!"
        )


# ---------------------------------
# DISPLAY RESPONSE PLAN
# ---------------------------------

plan = st.session_state.get("response_plan")


if plan and str(plan["incident_id"]) == str(incident_id):

    st.divider()

    st.markdown("### 06 · Prepared Response Plan")

    st.write("**Incident ID:**", plan["incident_id"])

    st.write("**Category:**", plan["category"])

    st.write("**Selected Actions:**")

    for index, action in enumerate(plan["actions"], start=1):

        st.success(
            f"{index}. {action}"
        )


    report = f"""
SENTINEL - INCIDENT RESPONSE PLAN

Incident ID: {plan['incident_id']}

Category: {plan['category']}

Description:
{plan['description']}

Created At:
{plan['created_at']}

Selected Response Actions:
"""

    for index, action in enumerate(plan["actions"], start=1):

        report += f"\n{index}. {action}"


    st.download_button(
        "Download Response Plan",
        data=report,
        file_name=f"response_plan_{incident_id}.txt",
        mime="text/plain",
        use_container_width=True
    )


    st.info(
        "This response plan is prepared for analyst review. "
        "It does not execute commands, isolate devices, block network "
        "traffic or modify external systems."
    )


# ---------------------------------
# FOOTER
# ---------------------------------

st.divider()

st.caption(
    "SENTINEL | RESPONSE COORDINATION"
)