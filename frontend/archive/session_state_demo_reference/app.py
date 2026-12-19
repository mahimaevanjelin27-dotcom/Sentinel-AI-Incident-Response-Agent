import streamlit as st
import pandas as pd
from ui import load_css, page_header, metric_card

st.set_page_config(
    page_title="Sentinel | Incident Response",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_css()

if "incident_history" not in st.session_state:
    st.session_state.incident_history = []

page_header(
    "Security Operations Dashboard",
    "A centralized workspace to monitor, analyze, and coordinate security incidents."
)

history = st.session_state.incident_history

demo = [
    {"ID": "DEMO-101", "Type": "Phishing", "Severity": "High", "Status": "Open"},
    {"ID": "DEMO-102", "Type": "Malware", "Severity": "Critical", "Status": "Investigating"},
    {"ID": "DEMO-103", "Type": "Unauthorized Access", "Severity": "Medium", "Status": "Resolved"},
    {"ID": "DEMO-104", "Type": "Brute Force", "Severity": "High", "Status": "Open"},
]

if history:
    df = pd.DataFrame(history)
    df.insert(0, "ID", [f"IR-{i:03d}" for i in range(1, len(df) + 1)])
else:
    df = pd.DataFrame(demo)

st.markdown('<div class="section-label">Live overview</div>', unsafe_allow_html=True)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total incidents", len(df))
c2.metric("Open incidents", int((df["Status"] == "Open").sum()))
c3.metric("Critical severity", int((df["Severity"] == "Critical").sum()))
c4.metric("Resolved", int((df["Status"] == "Resolved").sum()))

left, right = st.columns([1.45, 1])
with left:
    st.markdown('<div class="section-label">Recent security incidents</div>', unsafe_allow_html=True)
    st.dataframe(df, use_container_width=True, hide_index=True)
with right:
    st.markdown('<div class="section-label">Severity distribution</div>', unsafe_allow_html=True)
    st.bar_chart(df["Severity"].value_counts())

st.markdown('<div class="section-label">Operations workspace</div>', unsafe_allow_html=True)
a, b, c = st.columns(3)
with a:
    st.markdown('<div class="info-card"><h4>01 · Incident analysis</h4><p>Capture incident details, assess severity, and generate a response report.</p></div>', unsafe_allow_html=True)
with b:
    st.markdown('<div class="info-card"><h4>02 · Threat recommendations</h4><p>Review recommended security actions based on the incident category.</p></div>', unsafe_allow_html=True)
with c:
    st.markdown('<div class="info-card"><h4>03 · Response coordination</h4><p>Prepare and review a response plan before any real-world action is taken.</p></div>', unsafe_allow_html=True)

st.caption("Note: When no incidents have been recorded in this session, the dashboard displays demonstration records.")
