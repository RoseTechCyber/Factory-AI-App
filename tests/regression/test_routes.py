# tests/regression/test_routes.py
from unittest.mock import MagicMock, Mock

import pytest
from fastapi.testclient import TestClient

from api.main import app
from api import routes
from agents import diagnosis_agent
from database.models import Anomaly, EvaluationRun


@pytest.fixture
def api_client(monkeypatch, isolate_agent_database):
    # Ensure API routes use the isolated test database.
    monkeypatch.setattr(
        routes,
        "SessionLocal",
        isolate_agent_database
    )

    return TestClient(app)


# --------------------------------------------------
# 1. Health endpoint
# --------------------------------------------------

def test_health_endpoint(api_client):

    response = api_client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


# --------------------------------------------------
# 2. Analyze endpoint
# --------------------------------------------------

def test_analyze_endpoint(
    api_client,
    seed_machines
):

    payload = {
        "machine_id": "MX-001",
        "temperature": 95,
        "pressure": 3,
        "vibration": 2,
        "rpm": 50
    }

    response = api_client.post(
        "/analyze",
        json=payload
    )

    assert response.status_code == 200

    result = response.json()

    assert result["machine_id"] == "MX-001"
    assert result["severity"] == "warning"
    assert len(result["anomalies"]) == 1


# --------------------------------------------------
# 3. Complete factory workflow endpoint
# --------------------------------------------------

def test_factory_workflow_endpoint(
    api_client,
    seed_machines,
    monkeypatch
):

    mock_diagnose = Mock(
        return_value={
            "root_cause": "Abnormal machine operating conditions.",
            "action": "Inspect the machine cooling system.",
            "priority": "MEDIUM"
        }
    )

    monkeypatch.setattr(
        diagnosis_agent,
        "diagnose",
        mock_diagnose
    )

    # Prevent external Langfuse connections.
    mock_langfuse = MagicMock()

    mock_observation = MagicMock()

    mock_langfuse.start_as_current_observation.return_value.__enter__.return_value = (
        mock_observation
    )

    monkeypatch.setattr(
        routes,
        "langfuse",
        mock_langfuse
    )

    payload = {
        "machine_id": "MX-001",
        "temperature": 95,
        "pressure": 3,
        "vibration": 2,
        "rpm": 50
    }

    response = api_client.post(
        "/factory-workflow",
        json=payload
    )

    assert response.status_code == 200

    result = response.json()

    assert result["anomaly_result"]["severity"] == "warning"

    assert result["diagnosis_result"]["priority"] == "MEDIUM"

    assert "FACTORY HEALTH REPORT" in result["final_report"]

    assert "Plant-A" in result["final_report"]

    mock_diagnose.assert_called_once()
    mock_langfuse.flush.assert_called_once()


# --------------------------------------------------
# 4. Reports endpoint
# --------------------------------------------------

def test_reports_endpoint_groups_machine_records(
    api_client,
    db_session,
    seed_machines
):

    db_session.add_all([
        Anomaly(
            machine_id="MX-001",
            severity="warning",
            details="High temperature detected"
        ),
        Anomaly(
            machine_id="MX-001",
            severity="critical",
            details="High pressure detected"
        ),
        Anomaly(
            machine_id="MX-001",
            severity="critical",
            details="High pressure detected"
        )
    ])

    db_session.commit()

    response = api_client.get("/reports")

    assert response.status_code == 200

    result = response.json()

    assert result["report_header"]["company_name"] == (
        "TireForge Manufacturing Ltd."
    )

    assert result["total_machines"] == 1

    machine_report = result["reports"][0]

    assert machine_report["machine_id"] == "MX-001"
    assert machine_report["factory_floor"] == "Plant-A"
    assert machine_report["severity"] == "CRITICAL"
    assert machine_report["event_count"] == 3
    assert len(machine_report["latest_anomalies"]) == 2


# --------------------------------------------------
# 5. Reports filtering
# --------------------------------------------------

def test_reports_severity_filter(
    api_client,
    db_session,
    seed_machines
):

    db_session.add_all([
        Anomaly(
            machine_id="MX-001",
            severity="warning",
            details="High temperature detected"
        ),
        Anomaly(
            machine_id="MX-001",
            severity="critical",
            details="High pressure detected"
        )
    ])

    db_session.commit()

    response = api_client.get(
        "/reports",
        params={"severity": "critical"}
    )

    assert response.status_code == 200

    result = response.json()

    assert result["total_machines"] == 1

    assert result["report_header"]["filters"]["severity"] == "critical"

    assert result["reports"][0]["severity"] == "CRITICAL"
    assert result["reports"][0]["event_count"] == 1


# --------------------------------------------------
# 6. Evaluation endpoint
# --------------------------------------------------

def test_evaluate_endpoint(api_client):

    response = api_client.get("/evaluate")

    assert response.status_code == 200

    result = response.json()

    assert result["status"] == "success"
    assert result["accuracy"] == "100%"


# --------------------------------------------------
# 7. Evaluation history endpoint
# --------------------------------------------------

def test_evaluation_history_endpoint(
    api_client,
    db_session
):

    db_session.add_all([
        EvaluationRun(
            accuracy=95.0,
            passed=19,
            failed=1
        ),
        EvaluationRun(
            accuracy=100.0,
            passed=20,
            failed=0
        )
    ])

    db_session.commit()

    response = api_client.get("/evaluation-history")

    assert response.status_code == 200

    result = response.json()

    assert len(result) == 2
    assert result[0]["accuracy"] == 100.0
    assert result[0]["passed"] == 20
    assert result[0]["failed"] == 0


# --------------------------------------------------
# 8. Request validation
# --------------------------------------------------

def test_analyze_rejects_missing_sensor_field(api_client):

    payload = {
        "machine_id": "MX-001",
        "temperature": 95,
        "pressure": 3,
        "vibration": 2
    }

    response = api_client.post(
        "/analyze",
        json=payload
    )

    assert response.status_code == 422
