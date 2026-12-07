from datetime import datetime
from database.session import SessionLocal
from database.models import Machine


def report_agent(state):

    anomaly_result = state["anomaly_result"]
    diagnosis_result = state["diagnosis_result"]

    company_name = "TireForge Manufacturing Ltd."

    machine_id = state["machine_id"]
    severity = anomaly_result["severity"].upper()

    # Retrieve machine location from database
    db = SessionLocal()

    try:
        machine = db.query(Machine).filter(
            Machine.machine_id == machine_id
        ).first()

        factory_floor = (
            machine.location if machine
            else "Location not registered"
        )

    finally:
        db.close()

    # Generate timestamp using server's local timezone
    timestamp = datetime.now().astimezone().strftime(
        "%d %B %Y, %H:%M:%S %Z"
    )

    # Format anomalies
    anomaly_list = anomaly_result.get("anomalies", [])

    anomalies = (
        "\n".join(f"- {item}" for item in anomaly_list)
        if anomaly_list
        else "No anomalies detected."
    )

    # Diagnosis
    root_cause = diagnosis_result.get(
        "root_cause", "Diagnosis unavailable."
    )

    action = diagnosis_result.get(
        "action", "Refer machine for operator inspection."
    )

    # Monitoring status
    if severity == "HEALTHY":
        monitoring_status = (
            "Operating within configured thresholds."
        )

    elif severity == "WARNING":
        monitoring_status = (
            "Operating outside one or more configured "
            "thresholds. Operator attention recommended."
        )

    elif severity == "CRITICAL":
        monitoring_status = (
            "Critical threshold violations detected. "
            "Immediate operator inspection required."
        )

    else:
        monitoring_status = (
            "Monitoring status requires verification."
        )

    # Final report
    report = f"""
{company_name}
FACTORY HEALTH REPORT
INDUSTRIAL MACHINE MONITORING SYSTEM

Company: {company_name}
Factory Floor / Location: {factory_floor}
Machine: {machine_id}
Timestamp: {timestamp}

Severity: {severity}

Anomalies:
{anomalies}

Root Cause:
{root_cause}

Recommended Action:
{action}

Monitoring Status:
{monitoring_status}

Automated Factory Monitoring Report | TireForge
""".strip()

    state["final_report"] = report

    return state
