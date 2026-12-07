import pytest

from agents.report_agent import report_agent


@pytest.mark.parametrize(
    "severity, anomalies, expected_status",
    [
        (
            "healthy",
            [],
            "Operating within configured thresholds."
        ),
        (
            "warning",
            ["temperature: HIGH ALERT - 95.0 °C"],
            "Operator attention recommended."
        ),
        (
            "critical",
            [
                "temperature: HIGH ALERT - 95.0 °C",
                "pressure: HIGH ALERT - 5.0 bar",
            ],
            "Immediate operator inspection required."
        ),
    ],
)
def test_report_agent_generates_correct_report(
    isolate_agent_database,
    seed_machines,
    severity,
    anomalies,
    expected_status
):
    state = {
        "machine_id": "MX-001",
        "temperature": 95.0,
        "pressure": 5.0,
        "vibration": 5.0,
        "rpm": 70.0,
        "anomaly_result": {
            "machine_id": "MX-001",
            "severity": severity,
            "anomalies": anomalies,
            "status": severity
        },
        "diagnosis_result": {
            "root_cause": "Abnormal machine operating conditions.",
            "action": "Inspect the machine and its operating systems.",
            "priority": "HIGH"
        },
        "final_report": ""
    }

    result = report_agent(state)
    report = result["final_report"]

    assert "TireForge Manufacturing Ltd." in report
    assert "FACTORY HEALTH REPORT" in report
    assert "Plant-A" in report
    assert "MX-001" in report
    assert f"Severity: {severity.upper()}" in report
    assert "Abnormal machine operating conditions." in report
    assert "Inspect the machine and its operating systems." in report
    assert expected_status in report
    assert report.strip() != ""