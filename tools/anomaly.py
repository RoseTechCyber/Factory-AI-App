# tools/anomaly.py

from database.session import SessionLocal
from database.models import Anomaly
from tools.thresholds import check_thresholds


def detect_anomalies(payload):

    anomalies = check_thresholds(
        payload["machine_id"],
        payload
    )

    if len(anomalies) == 0:
        severity = "healthy"

    elif len(anomalies) == 1:
        severity = "warning"

    else:
        severity = "critical"

    db = SessionLocal()

    try:

        record = Anomaly(
            machine_id=payload["machine_id"],
            severity=severity,
            details=(", ".join(anomalies)
               if anomalies
               else "No anomalies detected"
        )
        )

        db.add(record)
        db.commit()

    finally:
        db.close()

    return {
        "machine_id": payload["machine_id"],
        "severity": severity,
        "anomalies": anomalies
    }
    
