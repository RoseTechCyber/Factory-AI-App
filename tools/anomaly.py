# tools/anomaly.py

from database.session import SessionLocal
from database.models import Anomaly
from tools.thresholds import check_thresholds


def detect_anomalies(payload):

    machine_id = payload["machine_id"]

    # Support either nested or flat telemetry payloads.
    telemetry = payload.get("telemetry", payload)

    # Run minimum, maximum and unit validation.
    anomalies = check_thresholds(
        machine_id,
        telemetry
    )

    # Determine machine severity.
    if len(anomalies) == 0:
        severity = "healthy"

    elif len(anomalies) == 1:
        severity = "warning"

    else:
        severity = "critical"

    db = SessionLocal()

    try:
        record = Anomaly(
            machine_id=machine_id,
            severity=severity,
            details=(
                "; ".join(anomalies)
                if anomalies
                else "No anomalies detected"
            )
        )

        db.add(record)
        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

    return {
        "machine_id": machine_id,
        "severity": severity,
        "anomalies": anomalies,
        "status": severity
    }
