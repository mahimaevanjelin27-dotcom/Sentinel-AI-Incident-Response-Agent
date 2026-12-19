import streamlit as st
from ui import load_css, page_header

st.set_page_config(page_title="Security Recommendations", page_icon="🛡️", layout="wide")
load_css()
page_header("Security Recommendations", "Review response guidance based on the selected incident category.")

recommendations = {
    "Phishing": ("High", [
        "Do not open additional links or attachments in the suspicious message.",
        "Preserve the email and its headers for investigation.",
        "Reset credentials if they may have been exposed.",
        "Enable multi-factor authentication and report the sender."
    ]),
    "Malware": ("Critical", [
        "Follow your organization's process to isolate the affected endpoint.",
        "Preserve relevant evidence before remediation.",
        "Run an approved endpoint protection scan.",
        "Review system activity and check for signs of spread."
    ]),
    "Unauthorized Access": ("High", [
        "Secure the affected account and review active sessions.",
        "Reset credentials if compromise is suspected.",
        "Review authentication and privilege-change logs.",
        "Enable multi-factor authentication."
    ]),
    "Brute Force": ("High", [
        "Review repeated authentication failures.",
        "Apply account lockout or rate-limiting controls.",
        "Block only sources verified as malicious.",
        "Reset credentials if an account was compromised."
    ]),
    "Data Breach": ("Critical", [
        "Restrict access to the affected information.",
        "Identify the type and scope of exposed data.",
        "Preserve evidence and relevant audit logs.",
        "Notify the designated security and privacy teams."
    ]),
    "Suspicious Activity": ("Medium", [
        "Review relevant system and authentication logs.",
        "Compare the activity with expected user behavior.",
        "Monitor affected accounts and devices.",
        "Escalate if evidence supports a security incident."
    ])
}

incident_type = st.selectbox("Incident category", list(recommendations.keys()))

if st.button("Generate recommendations", use_container_width=True):
    priority, items = recommendations[incident_type]
    st.markdown("### Recommendation summary")
    col1, col2 = st.columns(2)
    col1.metric("Selected category", incident_type)
    col2.metric("Suggested priority", priority)
    st.markdown("### Recommended actions")
    for index, item in enumerate(items, start=1):
        st.markdown(
            f'<div class="info-card"><h4>Action {index:02d}</h4><p>{item}</p></div>',
            unsafe_allow_html=True
        )
    st.caption("These are general rule-based suggestions. Validate them against your organization's incident response policy.")
