# tests/regression/test_agents.py
from unittest.mock import Mock

from agents.anomaly_agent import anomaly_agent
from agents import diagnosis_agent

from database.models import Anomaly, Diagnosis

from datetime import datetime, timezone

default=lambda: datetime.now(timezone.utc)


# --------------------------------------------------
# TF-AG-001: Healthy machine
# --------------------------------------------------

def test_healthy_machine_skips_gemini(
    db_session,
    isolate_agent_database,
    seed_machines,
    monkeypatch
):

    # Gemini must not be called for healthy machines.
    mock_diagnose = Mock(
        side_effect=AssertionError(
            "Gemini should not be called for healthy machines"
        )
    )

    monkeypatch.setattr(
        diagnosis_agent,
        "diagnose",
        mock_diagnose
    )

    state = {
        "machine_id": "MX-001",
        "temperature": 80,
        "pressure": 3,
        "vibration": 2,
        "rpm": 50
    }

    state = anomaly_agent(state)
    state = diagnosis_agent.diagnosis_agent(state)

    # Verify anomaly classification.
    assert state["anomaly_result"]["severity"] == "healthy"
    assert state["anomaly_result"]["anomalies"] == []

    # Verify healthy diagnosis.
    assert state["diagnosis_result"]["priority"] == "NONE"
    assert state["diagnosis_result"]["root_cause"] == (
        "No anomaly detected."
    )

    # Verify Gemini was never called.
    mock_diagnose.assert_not_called()

    # Verify anomaly record was saved.
    anomaly_records = db_session.query(Anomaly).all()

    assert len(anomaly_records) == 1
    assert anomaly_records[0].severity == "healthy"

    # Healthy machines should not create diagnosis records.
    diagnosis_records = db_session.query(Diagnosis).all()

    assert len(diagnosis_records) == 0


# --------------------------------------------------
# TF-AG-002: Warning machine
# --------------------------------------------------

def test_warning_machine_saves_diagnosis(
    db_session,
    isolate_agent_database,
    seed_machines,
    monkeypatch
):

    # Simulate a successful Gemini response.
    mock_diagnose = Mock(
        return_value={
            "root_cause": "Abnormal temperature detected.",
            "action": "Inspect the machine cooling system.",
            "priority": "MEDIUM"
        }
    )

    monkeypatch.setattr(
        diagnosis_agent,
        "diagnose",
        mock_diagnose
    )

    state = {
        "machine_id": "MX-001",
        "temperature": 95,
        "pressure": 3,
        "vibration": 2,
        "rpm": 50
    }

    state = anomaly_agent(state)
    state = diagnosis_agent.diagnosis_agent(state)

    # Verify warning classification.
    assert state["anomaly_result"]["severity"] == "warning"

    # Verify Gemini was called.
    mock_diagnose.assert_called_once()

    # Verify diagnosis result.
    assert state["diagnosis_result"]["priority"] == "MEDIUM"

    assert state["diagnosis_result"]["root_cause"] == (
        "Abnormal temperature detected."
    )

    # Verify anomaly was saved.
    anomaly_records = db_session.query(Anomaly).all()

    assert len(anomaly_records) == 1
    assert anomaly_records[0].severity == "warning"

    # Verify diagnosis was saved.
    diagnosis_records = db_session.query(Diagnosis).all()

    assert len(diagnosis_records) == 1

    saved_diagnosis = diagnosis_records[0]

    assert saved_diagnosis.machine_id == "MX-001"
    assert saved_diagnosis.priority == "MEDIUM"
    assert saved_diagnosis.recommendation == (
        "Inspect the machine cooling system."
    )

from google.genai.errors import ClientError


# --------------------------------------------------
# TF-AG-003: Critical machine
# --------------------------------------------------

def test_critical_machine_saves_high_priority_diagnosis(
    db_session,
    isolate_agent_database,
    seed_machines,
    monkeypatch
):

    mock_diagnose = Mock(
        return_value={
            "root_cause": "Multiple operating parameters exceeded limits.",
            "action": "Stop the machine and conduct an engineering inspection.",
            "priority": "HIGH"
        }
    )

    monkeypatch.setattr(
        diagnosis_agent,
        "diagnose",
        mock_diagnose
    )

    state = {
        "machine_id": "MX-001",
        "temperature": 95,
        "pressure": 5,
        "vibration": 5,
        "rpm": 70
    }

    state = anomaly_agent(state)
    state = diagnosis_agent.diagnosis_agent(state)

    assert state["anomaly_result"]["severity"] == "critical"
    assert len(state["anomaly_result"]["anomalies"]) == 4

    assert state["diagnosis_result"]["priority"] == "HIGH"

    mock_diagnose.assert_called_once()

    saved_diagnosis = db_session.query(Diagnosis).one()

    assert saved_diagnosis.machine_id == "MX-001"
    assert saved_diagnosis.priority == "HIGH"


# --------------------------------------------------
# TF-AG-004: Gemini quota fallback
# --------------------------------------------------

def test_gemini_quota_fallback(
    db_session,
    isolate_agent_database,
    seed_machines,
    monkeypatch
):

    # Simulate Gemini HTTP 429 quota exhaustion.
    mock_diagnose = Mock(
        side_effect=ClientError(
            429,
            {
                "error": {
                    "message": "Quota exceeded"
                }
            }
        )
    )

    monkeypatch.setattr(
        diagnosis_agent,
        "diagnose",
        mock_diagnose
    )

    state = {
        "machine_id": "MX-001",
        "temperature": 95,
        "pressure": 3,
        "vibration": 2,
        "rpm": 50
    }

    state = anomaly_agent(state)
    state = diagnosis_agent.diagnosis_agent(state)

    assert state["anomaly_result"]["severity"] == "warning"

    assert state["diagnosis_result"]["priority"] == "MEDIUM"

    assert "quota has been exhausted" in (
        state["diagnosis_result"]["root_cause"]
    )

    assert "operator inspection" in (
        state["diagnosis_result"]["action"]
    )

    mock_diagnose.assert_called_once()

    saved_diagnosis = db_session.query(Diagnosis).one()

    assert saved_diagnosis.priority == "MEDIUM"

