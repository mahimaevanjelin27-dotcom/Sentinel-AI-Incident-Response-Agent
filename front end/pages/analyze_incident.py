import streamlit as st
from datetime import datetime
from api import submit_incident

st.set_page_config(
    page_title="Incident Analysis",
    page_icon="🔍",
    layout="wide"
)

st.title("🔍 Incident Analysis")
st.write("Analyze security incidents using AI-powered incident response.")

st.divider()

st.subheader("Enter Incident Details")

with st.form("incident_form"):

    category = st.selectbox(
        "Incident Category",
        [
            "Phishing",
            "Malware",
            "Unauthorized Access",
            "Brute Force",
            "Data Breach",
            "Suspicious Activity",
            "Server Down",
            "Other"
        ]
    )

    source = st.text_input(
        "Incident Source",
        placeholder="Example: Monitoring System"
    )

    reported_by = st.text_input(
        "Reported By",
        placeholder="Enter your name or role"
    )

    description = st.text_area(
        "Incident Description",
        placeholder="Describe what happened..."
    )

    submitted = st.form_submit_button(
        "Analyze Incident",
        use_container_width=True
    )


if submitted:

    if not description.strip():
        st.warning("Please enter an incident description.")

    else:

        with st.spinner("AI is analyzing the incident..."):

            result = submit_incident(
                category,
                source,
                reported_by,
                description
            )

        if result:

            st.success("Incident analyzed successfully!")

            st.divider()

            st.subheader("📊 Incident Details")

            col1, col2 = st.columns(2)

            with col1:
                st.metric("Incident ID", result["id"])
                st.write("**Category:**", result["category"])
                st.write("**Source:**", result["source"])

            with col2:
                st.write("**Reported By:**", result["reported_by"])
                st.write("**Date:**", result.get("created_at", "Not available"))

            st.divider()

            st.subheader("🤖 AI Incident Analysis")

            st.markdown(result["analysis"])

            st.divider()

            report = f"""
INCIDENT RESPONSE REPORT

Incident ID: {result['id']}
Category: {result['category']}
Source: {result['source']}
Reported By: {result['reported_by']}
Date: {result.get('created_at', 'Not available')}

Description:
{result['description']}

AI Analysis:
{result['analysis']}
"""

            st.download_button(
                "📥 Download Incident Report",
                data=report,
                file_name=f"incident_report_{result['id']}.txt",
                mime="text/plain"
            )

        else:
            st.error("Unable to analyze incident. Please check backend connection.")
