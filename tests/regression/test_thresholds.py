# tests/regression/thresholds.py
import pytest

from tools.thresholds import check_thresholds


# --------------------------------------------------
# 1. Core threshold regression cases
# --------------------------------------------------

@pytest.mark.parametrize(
    "case_id, telemetry, expected_count, expected_text",
    [
        (
            "TF-001",
            {
                "temperature": 80,
                "pressure": 3,
                "vibration": 2,
                "rpm": 50
            },
            0,
            None
        ),
        (
            "TF-002",
            {
                "temperature": 95,
                "pressure": 3,
                "vibration": 2,
                "rpm": 50
            },
            1,
            "temperature: HIGH ALERT"
        ),
        (
            "TF-003",
            {
                "temperature": 95,
                "pressure": 5,
                "vibration": 5,
                "rpm": 70
            },
            4,
            "HIGH ALERT"
        ),
        (
            "TF-004",
            {
                "temperature": 50,
                "pressure": 1,
                "vibration": 0,
                "rpm": 30
            },
            3,
            "LOW ALERT"
        ),
    ]
)
def test_threshold_regression_cases(
    case_id,
    telemetry,
    expected_count,
    expected_text
):
    anomalies = check_thresholds("MX-001", telemetry)

    assert len(anomalies) == expected_count, (
        f"{case_id}: unexpected anomaly count: {anomalies}"
    )

    if expected_text:
        assert any(
            expected_text in anomaly
            for anomaly in anomalies
        ), f"{case_id}: expected alert not found"


# --------------------------------------------------
# 2. Zero vibration is valid
# --------------------------------------------------

def test_zero_vibration_is_not_an_anomaly():

    telemetry = {
        "temperature": 80,
        "pressure": 3,
        "vibration": 0,
        "rpm": 50
    }

    anomalies = check_thresholds("MX-001", telemetry)

    assert not any("vibration" in item for item in anomalies)


# --------------------------------------------------
# 3. Missing sensor reading
# --------------------------------------------------

def test_missing_sensor_reading():

    telemetry = {
        "pressure": 3,
        "vibration": 2,
        "rpm": 50
    }

    anomalies = check_thresholds("MX-001", telemetry)

    assert len(anomalies) == 1
    assert "temperature: missing sensor reading" in anomalies[0]


# --------------------------------------------------
# 4. Invalid numerical reading
# --------------------------------------------------

def test_invalid_sensor_reading():

    telemetry = {
        "temperature": "invalid",
        "pressure": 3,
        "vibration": 2,
        "rpm": 50
    }

    anomalies = check_thresholds("MX-001", telemetry)

    assert len(anomalies) == 1
    assert "temperature: invalid numerical reading" in anomalies[0]


# --------------------------------------------------
# 5. Non-finite numerical reading
# --------------------------------------------------

@pytest.mark.parametrize("invalid_value", [float("nan"), float("inf")])
def test_non_finite_sensor_reading(invalid_value):

    telemetry = {
        "temperature": invalid_value,
        "pressure": 3,
        "vibration": 2,
        "rpm": 50
    }

    anomalies = check_thresholds("MX-001", telemetry)

    assert len(anomalies) == 1
    assert "temperature: invalid numerical reading" in anomalies[0]


# --------------------------------------------------
# 6. Unsupported machine ID
# --------------------------------------------------

def test_unknown_machine_id():

    telemetry = {
        "temperature": 80,
        "pressure": 3,
        "vibration": 2,
        "rpm": 50
    }

    with pytest.raises(ValueError, match="Unknown machine ID"):
        check_thresholds("UNKNOWN-999", telemetry)


# --------------------------------------------------
# 7. Unsupported measurement unit
# --------------------------------------------------

def test_unsupported_measurement_unit():

    telemetry = {
        "temperature": 80,
        "pressure": 3,
        "pressure_unit": "psi",
        "vibration": 2,
        "rpm": 50
    }

    anomalies = check_thresholds("MX-001", telemetry)

    assert len(anomalies) == 1
    assert "pressure: unsupported unit" in anomalies[0]


# --------------------------------------------------
# 8. Accepted unit representation
# --------------------------------------------------

def test_accepted_temperature_unit_alias():

    telemetry = {
        "temperature": 80,
        "temperature_unit": "Celsius",
        "pressure": 3,
        "vibration": 2,
        "rpm": 50
    }

    anomalies = check_thresholds("MX-001", telemetry)

    assert anomalies == []
