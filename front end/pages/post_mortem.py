import streamlit as st
from datetime import datetime

from ui import load_css, page_header
from api import get_incidents


st.set_page_config(
    page_title="Post-Mortem Analysis",
    page_icon="📝",
    layout="wide"
)

load_css()

page_header(
    "Post-Mortem Analysis",
    "Review incidents, document lessons learned, and prevent future failures."
)


# ---------------------------------
# SESSION STORAGE
# ---------------------------------

if "postmortems" not in st.session_state:
    st.session_state.postmortems = []


# ---------------------------------
# HELPER FUNCTION
# ---------------------------------

def get_value(item, *keys, default="Not provided"):

    for key in keys:
        value = item.get(key)

        if value is not None and value != "":
            return value

    return default


# ---------------------------------
# FETCH INCIDENTS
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


incidents = [
    item for item in incidents
    if isinstance(item, dict)
    and get_value(item, "id", "ID", default=None) is not None
]


if not incidents:

    st.info("No incidents available. Submit an incident first.")
    st.stop()


# ---------------------------------
# INCIDENT SELECTION
# ---------------------------------

selected_incident = st.selectbox(
    "Choose an incident",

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

category = get_value(
    selected_incident,
    "category",
    "Category",
    "Type",
    default="Unknown"
)

description = get_value(
    selected_incident,
    "description",
    "Description",
    default="No description available"
)

created_at = get_value(
    selected_incident,
    "created_at",
    "Date"
)

analysis = get_value(
    selected_incident,
    "analysis",
    "Analysis",
    default="No AI analysis available."
)


# ---------------------------------
# INCIDENT OVERVIEW
# ---------------------------------

st.divider()

st.markdown("### 02 · Incident Overview")

c1, c2, c3 = st.columns(3)

c1.metric("Incident ID", incident_id)

c2.metric("Category", category)

c3.metric(
    "Status",
    get_value(selected_incident, "status", "Status", default="Open")
)

st.markdown("**Incident Description**")
st.info(description)

st.write("**Created At:**", created_at)

with st.expander("View Original AI Analysis"):
    st.markdown(analysis)


# ---------------------------------
# POST-MORTEM FORM
# ---------------------------------

st.divider()

st.markdown("### 03 · Post-Mortem Documentation")

st.caption(
    "Complete this report after reviewing the incident and its resolution."
)

with st.form(f"postmortem_form_{incident_id}"):

    col1, col2 = st.columns(2)

    with col1:

        incident_title = st.text_input(
            "Incident Title",
            value=f"{category} Incident"
        )

        start_time = st.text_input(
            "Incident Start Time",
            value=str(created_at)
        )

    with col2:

        resolution_time = st.text_input(
            "Resolution Time",
            placeholder="Example: 12:30 PM"
        )

        team = st.text_input(
            "Responsible Team",
            placeholder="Example: Security Operations Team"
        )

    st.markdown("#### Incident Summary")

    summary = st.text_area(
        "What happened?",
        value=description,
        height=100
    )

    st.markdown("#### Root Cause and Resolution")

    root_cause = st.text_area(
        "Confirmed Root Cause",
        placeholder="Explain the verified reason behind the incident...",
        height=100
    )

    resolution = st.text_area(
        "Resolution Steps",
        placeholder="Describe the steps followed to resolve the incident...",
        height=100
    )

    st.markdown("#### Lessons Learned")

    went_well = st.text_area(
        "What Went Well?",
        placeholder="Mention successful actions and processes...",
        height=80
    )

    went_wrong = st.text_area(
        "What Went Wrong?",
        placeholder="Mention delays, failures or challenges...",
        height=80
    )

    lessons = st.text_area(
        "Lessons Learned",
        placeholder="What did the team learn from this incident?",
        height=80
    )

    prevention = st.text_area(
        "Future Prevention Measures",
        placeholder="What steps can prevent similar incidents?",
        height=100
    )

    submitted = st.form_submit_button(
        "Create Post-Mortem Report",
        use_container_width=True
    )


# ---------------------------------
# GENERATE REPORT
# ---------------------------------

if submitted:

    if not summary.strip():

        st.warning("Please enter the incident summary.")

    elif not root_cause.strip():

        st.warning("Please document the confirmed root cause.")

    elif not resolution.strip():

        st.warning("Please enter the resolution steps.")

    else:

        report = {

            "Incident ID": incident_id,

            "Title": incident_title or "Untitled Incident",

            "Category": category,

            "Start Time": start_time,

            "Resolution Time": resolution_time or "Not provided",

            "Team": team or "Not provided",

            "Summary": summary,

            "Root Cause": root_cause,

            "Resolution": resolution,

            "What Went Well": went_well or "Not documented",

            "What Went Wrong": went_wrong or "Not documented",

            "Lessons Learned": lessons or "Not documented",

            "Prevention Measures": prevention or "Not documented",

            "Created At": datetime.now().strftime("%Y-%m-%d %H:%M")
        }

        st.session_state.postmortems.append(report)

        st.success("Post-Mortem Report created successfully!")


# ---------------------------------
# REPORT PREVIEW
# ---------------------------------

st.divider()

st.markdown("### 04 · Generated Post-Mortem Reports")

reports = [
    report
    for report in st.session_state.postmortems
    if str(report["Incident ID"]) == str(incident_id)
]


if reports:

    report = reports[-1]

    c1, c2, c3 = st.columns(3)

    c1.metric("Incident ID", report["Incident ID"])

    c2.metric("Category", report["Category"])

    c3.metric("Responsible Team", report["Team"])

    for heading, key in [
        ("Incident Summary", "Summary"),
        ("Confirmed Root Cause", "Root Cause"),
        ("Resolution Steps", "Resolution"),
        ("What Went Well", "What Went Well"),
        ("What Went Wrong", "What Went Wrong"),
        ("Lessons Learned", "Lessons Learned"),
        ("Prevention Measures", "Prevention Measures")
    ]:

        st.markdown(f"#### {heading}")

        st.write(report[key])


    report_text = "\n\n".join(
        f"{key}:\n{value}"
        for key, value in report.items()
    )

    st.download_button(
        "Download Post-Mortem Report",
        data=report_text,
        file_name=f"Post_Mortem_{incident_id}.txt",
        mime="text/plain",
        use_container_width=True
    )

else:

    st.info("No post-mortem report created for this incident yet.")


# ---------------------------------
# PREVIOUS REPORTS
# ---------------------------------

st.divider()

st.markdown("### 05 · Previous Post-Mortem Reports")

if st.session_state.postmortems:

    for report in reversed(st.session_state.postmortems):

        with st.expander(
            f"Incident {report['Incident ID']} | {report['Title']}"
        ):

            st.write("**Root Cause:**", report["Root Cause"])

            st.write("**Resolution:**", report["Resolution"])

            st.write("**Lessons Learned:**", report["Lessons Learned"])

else:

    st.info("No post-mortem reports created yet.")


st.caption(
    "SENTINEL | POST-MORTEM ANALYSIS"
)

st.caption(
    "Reports are currently stored in Streamlit session state. "
    "Permanent database storage requires a backend endpoint."
)