import streamlit as st
import pandas as pd
from ui import load_css, page_header

st.set_page_config(page_title="Incident History", page_icon="📋", layout="wide")
load_css()
page_header("Incident History", "Review incidents recorded during the current application session.")

history = st.session_state.get("incident_history", [])

if not history:
    st.info("No incidents have been recorded in this session yet. Add one from Incident Analysis.")
else:
    df = pd.DataFrame(history)
    a, b, c = st.columns(3)
    a.metric("Total incidents", len(df))
    b.metric("High severity", int((df["Severity"] == "High").sum()))
    c.metric("Critical severity", int((df["Severity"] == "Critical").sum()))

    st.markdown("### Recorded incidents")
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.markdown("### Incident details")
    chosen = st.selectbox(
        "Choose an incident",
        range(len(history)),
        format_func=lambda i: f"{history[i]['Type']} · {history[i]['Date']}"
    )
    item = history[chosen]
    x, y = st.columns(2)
    with x:
        st.write("**Category:**", item["Type"])
        st.write("**Severity:**", item["Severity"])
        st.write("**Status:**", item["Status"])
    with y:
        st.write("**Source:**", item["Source"])
        st.write("**Reported by:**", item.get("Reported By", "Not provided"))
    st.write("**Description:**")
    st.write(item["Description"])
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("Export history as CSV", csv, "incident_history.csv", "text/csv")

st.caption("Current version stores history in Streamlit session state. It is not permanent database storage.")
