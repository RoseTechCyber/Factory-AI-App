#  tests/regression/test_factory_graph.py
from unittest.mock import Mock

import pytest

from workflows.factory_graph import factory_graph
from agents import diagnosis_agent


@pytest.mark.parametrize(
    "telemetry, expected_severity, expected_priority",
    [
        (
            {
                "temperature": 80,
                "pressure": 3,
                "vibration": 2,
                "rpm": 50,
            },
            "healthy",
            "NONE",
        ),
        (
            {
                "temperature": 95,
                "pressure": 3,
                "vibration": 2,
                "rpm": 50,
            },
            "warning",
            "MEDIUM",
        ),
        (
            {
                "temperature": 95,
                "pressure": 5,
                "vibration": 5,
                "rpm": 70,
            },
            "critical",
            "HIGH",
        ),
    ],
)
def test_complete_factory_graph(
    isolate_agent_database,
    seed_machines,
    monkeypatch,
    telemetry,
    expected_severity,
    expected_priority,
):
    # Mock Gemini diagnosis so no external API call is made.
    mock_diagnose = Mock(
        return_value={
            "root_cause": "Abnormal machine operating conditions.",
            "action": "Inspect the machine and its operating systems.",
            "priority": expected_priority,
        }
    )

    monkeypatch.setattr(
        diagnosis_agent,
        "diagnose",
        mock_diagnose
    )

    workflow_input = {
        "machine_id": "MX-001",
        **telemetry,
    }

    result = factory_graph.invoke(workflow_input)

    # Verify anomaly detection.
    assert result["anomaly_result"]["severity"] == expected_severity

    # Verify diagnosis.
    assert result["diagnosis_result"]["priority"] == expected_priority

    # Verify final report.
    report = result["final_report"]

    assert "TireForge Manufacturing Ltd." in report
    assert "FACTORY HEALTH REPORT" in report
    assert "MX-001" in report
    assert "Plant-A" in report
    assert f"Severity: {expected_severity.upper()}" in report

    if expected_severity == "healthy":
        mock_diagnose.assert_not_called()
        assert "No anomaly detected." in report
    else:
        mock_diagnose.assert_called_once()
        assert "Abnormal machine operating conditions." in report
        assert "Inspect the machine and its operating systems." in report
