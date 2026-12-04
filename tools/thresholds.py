# tools/thresholds.py
THRESHOLDS = {

    "MX-001": {
        "temperature": 120,
        "pressure": 70,
        "vibration": 5.0
    },

    "EX-002": {
        "temperature": 180,
        "pressure": 80,
        "vibration": 6.0
    },

    "CP-003": {
        "temperature": 200,
        "pressure": 85,
        "vibration": 5.5
    },

    "CU-004": {
        "temperature": 40,
        "pressure": 45,
        "vibration": 5.0
    },

    "IS-005": {
        "temperature": 40,
        "pressure": 40,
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
