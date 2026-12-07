# tools/thresholds.py

THRESHOLDS = {
    "MX-001": {
        "temperature": {"min": 60, "max": 90, "unit": "°C"},
        "pressure":    {"min": 2.0, "max": 4.0, "unit": "bar"},
        "vibration":   {"min": 0, "max": 4.5, "unit": "mm/s"},
        "rpm":         {"min": 40, "max": 65, "unit": "rpm"},
    },

    "EX-002": {
        "temperature": {"min": 10.0, "max": 15.0, "unit": "°C"},
        "pressure":    {"min": 10.0, "max": 15.0, "unit": "bar"},
        "vibration":   {"min": 0, "max": 3.5, "unit": "mm/s"},
        "rpm":         {"min": 20, "max": 40, "unit": "rpm"},
    },

    "CP-003": {
        "temperature": {"min": 140, "max": 180, "unit": "°C"},
        "pressure":    {"min": 12.0, "max": 16.0, "unit": "bar"},
        "vibration":   {"min": 0, "max": 3.0, "unit": "mm/s"},
        "rpm":         {"min": 0, "max": 0, "unit": "rpm"},
    },

    "CU-004": {
        "temperature": {"min": 20, "max": 45, "unit": "°C"},
        "pressure":    {"min": 0.8, "max": 1.5, "unit": "bar"},
        "vibration":   {"min": 0, "max": 2.0, "unit": "mm/s"},
        "rpm":         {"min": 80, "max": 150, "unit": "rpm"},
    },

    "IS-005": {
        "temperature": {"min": 18, "max": 30, "unit": "°C"},
        "pressure":    {"min": 0.8, "max": 1.2, "unit": "bar"},
        "vibration":   {"min": 0, "max": 4.0, "unit": "mm/s"},
        "rpm":         {"min": 1500, "max": 2200, "unit": "rpm"},
    },
}


# Accepted representations of each unit.
UNIT_ALIASES = {
    "temperature": {
        "c": "°C",
        "°c": "°C",
        "celsius": "°C",
        "degc": "°C",
    },
    "pressure": {
        "bar": "bar",
    },
    "vibration": {
        "mm/s": "mm/s",
        "mmps": "mm/s",
    },
    "rpm": {
        "rpm": "rpm",
    },
}


def normalise_unit(parameter, unit):
    if unit is None:
        return None

    unit = str(unit).strip().lower()
    return UNIT_ALIASES.get(parameter, {}).get(unit)


def get_reading(parameter, telemetry):
    """
    Supports:
    1. {"temperature": {"value": 75, "unit": "°C"}}
    2. {"temperature": 75, "units": {"temperature": "°C"}}
    3. {"temperature": 75, "temperature_unit": "°C"}
    """

    reading = telemetry.get(parameter)

    if isinstance(reading, dict):
        value = reading.get("value")
        unit = reading.get("unit")
    else:
        value = reading
        unit = telemetry.get("units", {}).get(parameter)

        if unit is None:
            unit = telemetry.get(f"{parameter}_unit")

    return value, unit


def check_thresholds(machine_id, telemetry):

    machine_limits = THRESHOLDS.get(machine_id)

    if not machine_limits:
        raise ValueError(f"Unknown machine ID: {machine_id}")

    anomalies = []

    for parameter, limits in machine_limits.items():

        minimum = limits["min"]
        maximum = limits["max"]
        expected_unit = limits["unit"]

        value, supplied_unit = get_reading(
            parameter, telemetry
        )

        # Check for missing readings.
        if value is None:
            anomalies.append(
                f"{parameter}: missing sensor reading"
            )
            continue

        # Validate numerical reading.
        try:
            value = float(value)

            if not __import__("math").isfinite(value):
                raise ValueError

        except (TypeError, ValueError):
            anomalies.append(
                f"{parameter}: invalid numerical reading"
            )
            continue

        # Validate measurement unit.
        
        # If the payload has no explicit unit,
        # use the unit configured for this machine.
        if supplied_unit is None:
            actual_unit = expected_unit
        else:
            actual_unit = normalise_unit(
                parameter, supplied_unit
            )

        # Reject explicitly supplied unsupported units.
        if actual_unit is None:
            anomalies.append(
                f"{parameter}: unsupported unit "
                f"(received {supplied_unit}, "
                f"expected {expected_unit})"
            )
            continue

        # Reject explicitly supplied incompatible units.
        if actual_unit != expected_unit:
            anomalies.append(
        f"{parameter}: unit mismatch "
        f"(received {supplied_unit}, "
        f"expected {expected_unit})"
        )
            continue


        if actual_unit != expected_unit:
            anomalies.append(
                f"{parameter}: unit mismatch "
                f"(received {supplied_unit}, "
                f"expected {expected_unit})"
            )
            continue

        # Minimum threshold breach.
        if value < minimum:
            anomalies.append(
                f"{parameter}: LOW ALERT - "
                f"{value} {expected_unit} "
                f"is below minimum {minimum} {expected_unit}"
            )

        # Maximum threshold breach.
        elif value > maximum:
            anomalies.append(
                f"{parameter}: HIGH ALERT - "
                f"{value} {expected_unit} "
                f"exceeds maximum {maximum} {expected_unit}"
            )

    return anomalies
