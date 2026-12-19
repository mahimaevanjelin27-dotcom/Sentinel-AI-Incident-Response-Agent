import streamlit as st
import pandas as pd
from ui import load_css, page_header
from api import get_incidents

st.set_page_config(
    page_title="Incident History",
    page_icon="📋",
    layout="wide"
)

load_css()

page_header(
    "Incident History",
    "Track, review and investigate previously recorded security incidents."
)

# Fetch incidents from backend
with st.spinner("Loading incident history..."):
    result = get_incidents()

local_history = st.session_state.get("incident_history", [])

if isinstance(result, dict) and "error" in result:
    st.warning("Could not fetch records from backend. Showing locally available records.")
    history = local_history

else:
    # Handle different API response formats
    if isinstance(result, dict):
        history = result.get("incidents", result.get("data", []))
    else:
        history = result

    if not isinstance(history, list):
        history = []

    # Preserve additional details entered through the frontend
    for record in history:
        for local_record in local_history:
            if str(record.get("id")) == str(local_record.get("ID")):
                record["Type"] = local_record.get("Type", "Unknown")
                record["Source"] = local_record.get("Source", "Not provided")
                record["Reported By"] = local_record.get("Reported By", "Not provided")
                record["Severity"] = local_record.get("Severity", "Not assessed")
                record["Status"] = local_record.get("Status", "Open")
                break

# Prepare records for display
records = []
for item in history:

    records.append({
        "ID": item.get("id", item.get("ID", "N/A")),

        "Type": (
            item.get("category")
            or item.get("Type")
            or item.get("Category")
            or "Unknown"
        ),

        "Date": item.get(
            "created_at",
            item.get("Date", "Not available")
        ),

        "Severity": (
            item.get("severity")
            or item.get("Severity")
            or "Not assessed"
        ),

        "Status": (
            item.get("status")
            or item.get("Status")
            or "Open"
        ),

        "Source": (
            item.get("source")
            or item.get("Source")
            or "Not provided"
        ),

        "Reported By": (
            item.get("reported_by")
            or item.get("Reported By")
            or "Not provided"
        ),

        "Description": item.get(
            "description",
            item.get("Description", "No description")
        ),

        "Analysis": item.get(
            "analysis",
            item.get("Analysis", "No analysis available")
        )
    })


if not records:

    st.markdown("### No incidents recorded")

    st.info(
        "Your incident history is currently empty. "
        "Submit an incident through the Incident Analysis page to get started."
    )

else:

    df = pd.DataFrame(records)

    st.markdown("### Incident Overview")

    total = len(df)
    high = (df["Severity"] == "High").sum()
    critical = (df["Severity"] == "Critical").sum()
    resolved = (df["Status"] == "Resolved").sum()

    a, b, c, d = st.columns(4)

    a.metric("Total Incidents", total)
    b.metric("High Severity", int(high))
    c.metric("Critical", int(critical))
    d.metric("Resolved", int(resolved))

    st.divider()

    # Search and filters
    st.markdown("### Search & Filter")

    col1, col2, col3 = st.columns(3)

    with col1:
        search = st.text_input(
            "Search incidents",
            placeholder="Search by category or description..."
        )

    with col2:
        severity_filter = st.selectbox(
            "Severity",
            ["All", "Critical", "High", "Medium", "Low"]
        )

    with col3:
        status_filter = st.selectbox(
            "Status",
            ["All", "Open", "Investigating", "Resolved"]
        )

    filtered_df = df.copy()

    if search:
        search_columns = ["Type", "Description", "Source"]

        mask = filtered_df[search_columns].astype(str).apply(
            lambda column: column.str.contains(
                search, case=False, na=False
            )
        ).any(axis=1)

        filtered_df = filtered_df[mask]

    if severity_filter != "All":
        filtered_df = filtered_df[
            filtered_df["Severity"] == severity_filter
        ]

    if status_filter != "All":
        filtered_df = filtered_df[
            filtered_df["Status"] == status_filter
        ]

    st.divider()

    # Incident table
    st.markdown("### Recorded Incidents")

    st.caption(f"Showing {len(filtered_df)} of {total} incidents")

    display_columns = [
        "Type", "Date", "Severity", "Status", "Source"
    ]

    st.dataframe(
        filtered_df[display_columns],
        use_container_width=True,
        hide_index=True
    )

    # Incident details
    st.divider()
    st.markdown("### Incident Details")

    if not filtered_df.empty:

        selected_index = st.selectbox(
            "Select an incident",
            filtered_df.index,
            format_func=lambda i: (
                f"ID: {filtered_df.loc[i, 'ID']} | "
                f"{filtered_df.loc[i, 'Type']} | "
                f"{filtered_df.loc[i, 'Date']}"
            )
        )

        item = filtered_df.loc[selected_index]

        left, right = st.columns(2)

        with left:
            st.markdown("#### Incident Information")
            st.write("**Incident ID:**", item["ID"])
            st.write("**Category:**", item["Type"])
            st.write("**Severity:**", item["Severity"])
            st.write("**Status:**", item["Status"])
            st.write("**Date:**", item["Date"])

        with right:
            st.markdown("#### Reporting Information")
            st.write("**Source:**", item["Source"])
            st.write("**Reported By:**", item["Reported By"])

        st.markdown("#### Incident Description")
        st.info(item["Description"])

        st.markdown("#### AI Analysis")
        st.write(item["Analysis"])

    else:
        st.warning("No incidents match your selected filters.")

    # Export
    st.divider()
    st.markdown("### Export Reports")

    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Incident History (CSV)",
        data=csv,
        file_name="incident_history.csv",
        mime="text/csv",
        disabled=filtered_df.empty
    )

st.caption(
    "SENTINEL | Incident records are retrieved from the backend database."
)