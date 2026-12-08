
import os
import requests
import streamlit as st
import pandas as pd

# ----------------------------------
# Configuration
# ----------------------------------


st.set_page_config(
    page_title="TireForge Factory AI",
    page_icon="🏭",
    layout="wide"
)


# ----------------------------------
# API communication
# ----------------------------------

def api_request(method, endpoint, payload=None, params=None):

    url = f"{API_URL}{endpoint}"

    try:
        response = requests.request(
            method=method,
            url=url,
            json=payload,
            params=params,
            timeout=60
        )

        response.raise_for_status()

        if response.status_code == 204:
            return {}

        return response.json()

    except requests.exceptions.RequestException as error:
        st.error(f"API connection failed: {error}")
        return None

    except ValueError:
        st.error("The API returned an invalid JSON response.")
        return None


# ----------------------------------
# Sidebar navigation
# ----------------------------------

st.sidebar.title("🏭 TireForge AI")
st.sidebar.caption("Predictive Maintenance Platform")

page = st.sidebar.radio(
    "Navigation",
    [
        "Factory Overview",
        "Machine Monitoring",
        "Anomaly Detection",
        "AI Diagnosis",
        "Maintenance Reports",
        "Evaluation & Observability"
    ]
)

# ----------------------------------
# Factory Overview
# ----------------------------------

if page == "Factory Overview":

    st.title("Factory Intelligence Overview")
    st.caption("Real-time predictive maintenance monitoring")

    health = api_request("GET", "/health")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Backend Status",
            "ONLINE" if health and health.get("status") == "healthy"
            else "OFFLINE"
        )

    with col2:
        st.metric("AI Platform", "TireForge Factory AI")

    st.divider()

    reports = api_request("GET", "/reports")

    if reports:
        st.subheader("Maintenance Summary")
        st.json(reports)


# ----------------------------------
# Machine Monitoring
# ----------------------------------

elif page == "Machine Monitoring":

    st.title("Machine Monitoring")

    with st.form("machine_monitoring"):

        machine_id = st.text_input(
            "Machine ID",
            value="MX-001"
        )

        temperature = st.number_input(
            "Temperature (°C)",
            value=75.0
        )

        pressure = st.number_input(
            "Pressure",
            value=5.0
        )

        vibration = st.number_input(
            "Vibration",
            value=5.0
        )

        rpm = st.number_input(
            "RPM",
            value=70.0
        )

        submitted = st.form_submit_button(
            "Run Machine Analysis"
        )

    if submitted:

        payload = {
            "machine_id": machine_id,
            "temperature": temperature,
            "pressure": pressure,
            "vibration": vibration,
            "rpm": rpm
        }

        result = api_request(
            "POST",
            "/factory-workflow",
            payload
        )

        if result is not None:
            st.success("Machine analysis completed.")
            st.json(result)


# ----------------------------------
# Anomaly Detection
# ----------------------------------

elif page == "Anomaly Detection":

    st.title("Anomaly Detection Engine")

    with st.form("anomaly_form"):

        machine_id = st.text_input(
            "Machine ID",
            value="MX-001"
        )

        temperature = st.number_input(
            "Temperature (°C)", value=95.0
        )

        pressure = st.number_input(
            "Pressure", value=5.0
        )

        vibration = st.number_input(
            "Vibration", value=5.0
        )

        rpm = st.number_input(
            "RPM", value=70.0
        )

        submitted = st.form_submit_button(
            "Detect Anomalies"
        )

    if submitted:

        payload = {
            "machine_id": machine_id,
            "temperature": temperature,
            "pressure": pressure,
            "vibration": vibration,
            "rpm": rpm
        }

        result = api_request(
            "POST",
            "/analyze",
            payload
        )

        if result is not None:
            st.subheader("Detection Results")
            st.json(result)


# ----------------------------------
# AI Diagnosis
# ----------------------------------

elif page == "AI Diagnosis":

    st.title("AI Root Cause Diagnosis")

    st.info(
        "Submit machine readings to the Factory AI workflow "
        "for anomaly detection, diagnosis and recommendations."
    )

    with st.form("diagnosis_form"):

        machine_id = st.text_input("Machine ID", "MX-001")

        temperature = st.number_input(
            "Temperature (°C)", value=95.0
        )

        pressure = st.number_input("Pressure", value=5.0)

        vibration = st.number_input("Vibration", value=5.0)

        rpm = st.number_input("RPM", value=70.0)

        submitted = st.form_submit_button(
            "Generate AI Diagnosis"
        )

    if submitted:

        payload = {
            "machine_id": machine_id,
            "temperature": temperature,
            "pressure": pressure,
            "vibration": vibration,
            "rpm": rpm
        }

        result = api_request(
            "POST",
            "/factory-workflow",
            payload
        )

        if result is not None:
            st.subheader("AI Diagnosis Report")
            st.json(result)


# ----------------------------------
# Maintenance Reports
# ----------------------------------

elif page == "Maintenance Reports":

    st.title("Maintenance Reports")

    col1, col2 = st.columns(2)

    with col1:
        machine_id = st.text_input(
            "Filter by Machine ID (optional)"
        )

    with col2:
        severity = st.selectbox(
            "Severity",
            ["All", "low", "medium", "high", "critical"]
        )

    if st.button("Load Maintenance Reports"):

        params = {}

        if machine_id:
            params["machine_id"] = machine_id

        if severity != "All":
            params["severity"] = severity

        result = api_request(
            "GET",
            "/reports",
            params=params
        )

        if result is not None:

            st.subheader("Report Results")

            st.json(result)

            report_rows = result.get("reports", [])

            if report_rows:
                df = pd.DataFrame(report_rows)

                st.dataframe(
                    df,
                    use_container_width=True
                )

                st.download_button(
                    "Download Report CSV",
                    df.to_csv(index=False),
                    file_name="tireforge_maintenance_reports.csv",
                    mime="text/csv"
                )


# ----------------------------------
# Evaluation & Langfuse
# ----------------------------------

elif page == "Evaluation & Observability":

    st.title("AI Evaluation & Observability")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Run Backend Evaluation"):

            result = api_request("GET", "/evaluate")

            if result is not None:
                st.subheader("Evaluation Result")
                st.json(result)

    with col2:
        if st.button("Load Evaluation History"):

            history = api_request(
                "GET",
                "/evaluation-history"
            )

            if history is not None:

                st.subheader("Evaluation History")

                if history:
                    df = pd.DataFrame(history)

                    st.dataframe(
                        df,
                        use_container_width=True
                    )
                else:
                    st.info("No evaluation history available.")

    st.divider()

    st.subheader("Langfuse Observability")

    if LANGFUSE_URL:
        st.link_button(
            "Open Langfuse Dashboard",
            LANGFUSE_URL
        )
    else:
        st.info(
            "Configure LANGFUSE_URL to link your Langfuse dashboard."
        )
