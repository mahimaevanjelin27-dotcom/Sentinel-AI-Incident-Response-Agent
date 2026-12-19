import streamlit as st

from ui import load_css, page_header
from api import get_incidents


st.set_page_config(
    page_title="AI Security Recommendations",
    page_icon="🛡️",
    layout="wide"
)

load_css()

page_header(
    "AI Security Intelligence",
    "Analyze security incidents, review response guidance and explore similar cases.",
    "SENTINEL · INTELLIGENCE CENTER"
)


# ---------------------------------
# RECOMMENDATION DATABASE
# ---------------------------------

recommendations = {

    "Phishing": (
        "High",
        [
            "Preserve the suspicious email and its headers.",
            "Identify malicious links and attachments.",
            "Check whether users entered their credentials.",
            "Reset exposed credentials if necessary.",
            "Enable multi-factor authentication.",
            "Block verified malicious domains."
        ]
    ),

    "Malware": (
        "Critical",
        [
            "Identify the potentially infected endpoint.",
            "Follow organizational policy to isolate the affected device.",
            "Preserve relevant security evidence.",
            "Run an approved malware detection scan.",
            "Quarantine confirmed malicious files.",
            "Check other systems for possible infection."
        ]
    ),

    "Unauthorized Access": (
        "High",
        [
            "Identify the affected user account.",
            "Review authentication logs.",
            "Secure the affected account.",
            "Revoke suspicious active sessions.",
            "Review privilege changes.",
            "Enable multi-factor authentication."
        ]
    ),

    "Brute Force": (
        "High",
        [
            "Review repeated authentication failures.",
            "Identify affected accounts and source addresses.",
            "Check whether any login attempt succeeded.",
            "Apply approved rate-limiting controls.",
            "Secure compromised accounts.",
            "Monitor authentication activity."
        ]
    ),

    "Data Breach": (
        "Critical",
        [
            "Restrict access to affected information.",
            "Identify the scope of exposed data.",
            "Preserve relevant audit logs.",
            "Investigate unauthorized access.",
            "Notify the appropriate security and privacy teams.",
            "Document the incident and recovery actions."
        ]
    ),

    "Suspicious Activity": (
        "Medium",
        [
            "Review system and authentication logs.",
            "Identify unusual user activity.",
            "Check affected accounts and devices.",
            "Preserve relevant evidence.",
            "Monitor suspicious activity.",
            "Escalate verified threats."
        ]
    ),

    "Server Down": (
        "Critical",
        [
            "Verify server availability and outage scope.",
            "Check CPU, memory and disk utilization.",
            "Review application and system logs.",
            "Check database and network connectivity.",
            "Identify the affected service or process.",
            "Follow the approved recovery procedure.",
            "Verify server health after recovery."
        ]
    ),

    "Database Failure": (
        "Critical",
        [
            "Verify database server availability.",
            "Review database error logs.",
            "Check storage and resource utilization.",
            "Investigate connection failures.",
            "Verify backup availability.",
            "Follow the approved database recovery procedure.",
            "Check data consistency after recovery."
        ]
    ),

    "Network Failure": (
        "High",
        [
            "Identify affected network devices.",
            "Verify physical and wireless connectivity.",
            "Review network device logs.",
            "Check routing and firewall configurations.",
            "Identify connectivity failures.",
            "Apply approved network corrections.",
            "Verify connectivity after recovery."
        ]
    ),

    "Other": (
        "Medium",
        [
            "Collect incident details and supporting evidence.",
            "Identify affected systems and users.",
            "Review relevant security logs.",
            "Determine the scope and potential impact.",
            "Escalate the incident when required.",
            "Document investigation findings."
        ]
    )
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


def normalize_category(category):

    category = str(category).strip().lower()

    if category in ["server down", "server failure"]:
        return "server"

    return category


# ---------------------------------
# FETCH ACTUAL INCIDENTS
# ---------------------------------

st.markdown("### 01 · Incident Selection")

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


incidents = [
    item for item in incidents
    if isinstance(item, dict)
]


if not incidents:

    st.info(
        "No incidents available. Submit an incident first."
    )

    st.stop()


selected_incident = st.selectbox(
    "Select an incident",

    incidents,

    format_func=lambda item: (
        f"ID: {get_value(item, 'id', 'ID')} | "
        f"{get_value(item, 'category', 'Category', 'Type')}"
    )
)


# ---------------------------------
# SELECTED INCIDENT DETAILS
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

created_at = get_value(
    selected_incident,
    "created_at",
    "Date"
)


if category not in recommendations:

    category = "Other"


priority, actions = recommendations[category]


# ---------------------------------
# INCIDENT SUMMARY
# ---------------------------------

st.divider()

st.markdown("### 02 · Incident Intelligence")

c1, c2, c3 = st.columns(3)

c1.metric("Incident ID", incident_id)

c2.metric("Incident Category", category)

c3.metric("Suggested Priority", priority)

st.markdown("**Incident Description**")

st.info(description)

st.write("**Created At:**", created_at)


# ---------------------------------
# AI INCIDENT ANALYSIS
# ---------------------------------

st.divider()

st.markdown("### 03 · AI Incident Analysis")

st.markdown(analysis)


# ---------------------------------
# RESPONSE RECOMMENDATIONS
# ---------------------------------

st.divider()

st.markdown("### 04 · Recommended Response Actions")

st.caption(
    "Review the suggested response actions for the selected incident."
)

for index, action in enumerate(actions, start=1):

    st.markdown(
        f"""
        <div class="info-card">
            <h4>STEP {index:02d} · RESPONSE ACTION</h4>
            <p>{action}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


# ---------------------------------
# SIMILAR HISTORICAL INCIDENTS
# ---------------------------------

st.divider()

st.markdown("### 05 · Similar Historical Incidents")

st.caption(
    "Searching the backend database for previous incidents "
    "belonging to the same category."
)


selected_category_key = normalize_category(category)

similar_records = []

for item in incidents:

    item_id = str(get_value(item, "id", "ID"))

    current_id = str(incident_id)

    item_category = get_value(
        item,
        "category",
        "Category",
        "Type"
    )

    if (
        item_id != current_id
        and normalize_category(item_category) == selected_category_key
    ):

        similar_records.append(item)


search = st.text_input(
    "Search historical incidents",
    placeholder="Search by incident ID or description..."
)


filtered_records = []

for item in similar_records:

    item_text = (
        str(get_value(item, "id", "ID")) + " " +
        str(get_value(item, "description", "Description"))
    )

    if search.lower() in item_text.lower():

        filtered_records.append(item)


st.metric(
    "Matching Historical Incidents",
    len(filtered_records)
)


if filtered_records:

    for item in filtered_records:

        with st.expander(
            f"Incident ID: {get_value(item, 'id', 'ID')}"
        ):

            st.write(
                "**Category:**",
                get_value(item, "category", "Category")
            )

            st.write(
                "**Date:**",
                get_value(item, "created_at", "Date")
            )

            st.markdown("**Previous Incident Description**")

            st.write(
                get_value(item, "description", "Description")
            )

            st.markdown("**Previous AI Analysis**")

            st.write(
                get_value(item, "analysis", "Analysis")
            )

else:

    st.info(
        "No previous incidents found in this category. "
        "More historical records will improve recommendations."
    )


# ---------------------------------
# FOOTER
# ---------------------------------

st.divider()

st.caption(
    "Historical incidents are retrieved from the backend database. "
    "Recommendations are category-based guidance. "
    "Hindsight-based semantic memory retrieval is not connected yet."
)

st.caption(
    "SENTINEL | SECURITY INTELLIGENCE CENTER"
)