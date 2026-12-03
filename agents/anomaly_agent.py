# agents/anomaly_agent.py

from tools.threshold import check_thresholds


def detect_anomalies(payload):

    anomalies = check_thresholds(
        payload["machine_id"],
        payload
    )

    severity = (
        "critical"
        if len(anomalies) >= 2
        else "warning"
    )

    return {
        "machine_id": payload["machine_id"],
        "severity": severity,
        "anomalies": anomalies
    }
