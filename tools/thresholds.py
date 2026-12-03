THRESHOLDS = {
    "MX-001": {
        "temperature": 120,
        "vibration": 5.0
    },
    "EX-002": {
        "temperature": 180,
        "vibration": 6.0
    }
}

def check_thresholds(machine_id, telemetry):

    machine_limits = THRESHOLDS.get(machine_id)

    if not machine_limits:
        return []

    anomalies = []

    for key, limit in machine_limits.items():
        if telemetry[key] > limit:
            anomalies.append(
                f"{key} exceeds threshold"
            )

    return anomalies
