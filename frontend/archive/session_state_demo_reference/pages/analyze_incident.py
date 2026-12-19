import streamlit as st
from datetime import datetime
from ui import load_css, page_header

st.set_page_config(page_title="Incident Analysis", page_icon="🔍", layout="wide")
load_css()

if "incident_history" not in st.session_state:
    st.session_state.incident_history = []

page_header("Incident Analysis", "Record a security event and generate an initial triage assessment.")

with st.form("incident_form"):
    c1, c2 = st.columns(2)
    with c1:
        incident_type = st.selectbox("Incident category", [
            "Phishing", "Malware", "Unauthorized Access", "Brute Force",
            "Data Breach", "Suspicious Activity", "Other"
        ])
        source = st.text_input("Source IP / website / asset", placeholder="e.g. 192.168.1.10")
    with c2:
        reported_by = st.text_input("Reported by", placeholder="Analyst or team name")
        description = st.text_area("Incident description", height=125,
                                   placeholder="Describe what was observed...")
    submitted = st.form_submit_button("Analyze incident", use_container_width=True)

if submitted:
    if not description.strip():
        st.warning("Enter an incident description before submitting.")
    else:
        severity_map = {
            "Malware": "Critical", "Data Breach": "Critical",
            "Phishing": "High", "Unauthorized Access": "High",
            "Brute Force": "High", "Suspicious Activity": "Medium", "Other": "Medium"
        }
        risk_map = {
            "Phishing": ["Credential theft", "Malicious link interaction", "Account compromise"],
            "Malware": ["Endpoint infection", "Data damage or exfiltration", "Lateral movement"],
            "Unauthorized Access": ["Account compromise", "Sensitive data exposure", "Privilege misuse"],
            "Brute Force": ["Password guessing", "Account compromise", "Repeated authentication abuse"],
            "Data Breach": ["Sensitive information exposure", "Data theft", "Privacy impact"],
            "Suspicious Activity": ["Unusual system behavior", "Possible unauthorized activity"],
            "Other": ["Unknown security risk", "Further investigation required"]
        }
        action_map = {
            "Phishing": ["Preserve the message and headers", "Block confirmed malicious indicators", "Reset exposed credentials", "Enable multi-factor authentication"],
            "Malware": ["Isolate the affected endpoint following team policy", "Preserve evidence", "Run an approved endpoint scan", "Review relevant system logs"],
            "Unauthorized Access": ["Secure the affected account", "Review authentication logs", "Revoke suspicious sessions", "Enable multi-factor authentication"],
            "Brute Force": ["Review authentication logs", "Apply rate limiting or account lockout policy", "Block verified malicious sources", "Reset compromised credentials"],
            "Data Breach": ["Restrict access to exposed data", "Preserve investigation evidence", "Identify affected records", "Notify the security team"],
            "Suspicious Activity": ["Review system logs", "Check unusual login attempts", "Monitor affected assets", "Escalate verified threats"],
            "Other": ["Collect additional evidence", "Review relevant logs", "Assess potential impact", "Escalate if required"]
        }
        severity = severity_map[incident_type]
        record = {
            "Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "Type": incident_type,
            "Severity": severity,
            "Source": source or "Not provided",
            "Reported By": reported_by or "Not provided",
            "Description": description.strip(),
            "Status": "Open"
        }
        st.session_state.incident_history.append(record)

        st.markdown("### Triage result")
        x, y, z = st.columns(3)
        x.metric("Category", incident_type)
        y.metric("Initial severity", severity)
        z.metric("Status", "Open")

        st.markdown("### Potential risks")
        for item in risk_map[incident_type]:
            st.markdown(f"- {item}")

        st.markdown("### Suggested response actions")
        for item in action_map[incident_type]:
            st.markdown(f"- {item}")

        report = (
            "INCIDENT RESPONSE REPORT\n\n"
            f"Date: {record['Date']}\nType: {incident_type}\nSeverity: {severity}\n"
            f"Source: {record['Source']}\nReported by: {record['Reported By']}\n\n"
            f"Description:\n{record['Description']}\n\n"
            "Potential risks:\n" + "\n".join(risk_map[incident_type]) +
            "\n\nSuggested actions:\n" + "\n".join(action_map[incident_type])
        )
        st.download_button("Download incident report", report,
                           file_name="incident_report.txt", mime="text/plain")
        st.success("Incident recorded in the current session history.")
        st.caption("Severity is an initial rule-based triage label, not a verified threat assessment.")
