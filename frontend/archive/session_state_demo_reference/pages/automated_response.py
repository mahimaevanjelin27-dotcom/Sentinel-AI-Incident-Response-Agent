import streamlit as st
from ui import load_css, page_header

st.set_page_config(page_title="Response Coordination", page_icon="⚙️", layout="wide")
load_css()
page_header("Response Coordination", "Build a response checklist and track analyst confirmation.")

response_actions = {
    "Phishing": [
        "Preserve the suspicious email and headers",
        "Block confirmed malicious indicators",
        "Reset credentials if exposed",
        "Enable multi-factor authentication"
    ],
    "Malware": [
        "Request endpoint isolation through the approved security process",
        "Preserve investigation evidence",
        "Run an approved endpoint scan",
        "Review system logs"
    ],
    "Unauthorized Access": [
        "Secure the affected account",
        "Review login history",
        "Revoke suspicious sessions",
        "Reset credentials if compromise is confirmed"
    ],
    "Brute Force": [
        "Review failed login attempts",
        "Apply account lockout or rate limiting",
        "Block verified malicious sources",
        "Review account integrity"
    ],
    "Data Breach": [
        "Restrict access to exposed data",
        "Preserve relevant evidence",
        "Identify affected information",
        "Notify the security team"
    ],
    "Suspicious Activity": [
        "Review system logs",
        "Monitor affected assets",
        "Validate the activity with the asset owner",
        "Escalate confirmed threats"
    ]
}

incident_type = st.selectbox("Incident category", list(response_actions.keys()))
st.markdown("### Response checklist")
st.write("Select the steps that the response team plans to carry out or has verified.")
selected = []
for action in response_actions[incident_type]:
    if st.checkbox(action, key=f"{incident_type}_{action}"):
        selected.append(action)

st.markdown("---")
if st.button("Create response plan", use_container_width=True):
    if not selected:
        st.warning("Select at least one checklist item.")
    else:
        st.markdown("### Response plan")
        for item in selected:
            st.success(item)
        st.info(
            "Plan prepared for analyst review. This demo does not execute commands, "
            "isolate devices, block network traffic, or modify external systems."
        )
