# agents/diagnosis_agent.py

from database.models import Diagnosis
from database.session import SessionLocal

from tools.llm_diagnosis import diagnose
from google.genai.errors import ClientError


def diagnosis_agent(state):

    # Retrieve anomaly results
    anomaly_result = state["anomaly_result"]

    anomalies = anomaly_result.get("anomalies", [])
    severity = anomaly_result.get("severity", "healthy").lower()

    machine_id = state["machine_id"]

    # ------------------------------------------------
    # 1. HEALTHY MACHINE: Skip Gemini completely
    # ------------------------------------------------

    if severity == "healthy":

        state["diagnosis_result"] = {
            "root_cause": "No anomaly detected.",
            "action": "Continue routine machine monitoring.",
            "priority": "NONE"
        }

        return state

    # ------------------------------------------------
    # 2. WARNING / CRITICAL: Run AI diagnosis
    # ------------------------------------------------

    try:

        diagnosis_result = diagnose(
            machine_id,
            anomalies
        )

        diagnosis = {
            "root_cause": diagnosis_result["root_cause"],
            "action": diagnosis_result["action"],
            "priority": diagnosis_result["priority"]
        }

    # ------------------------------------------------
    # 3. GEMINI QUOTA / RATE LIMIT FALLBACK
    # ------------------------------------------------

    except ClientError as exc:

        error_code = (
            getattr(exc, "code", None)
            or getattr(exc, "status_code", None)
        )

        if error_code != 429:
            raise

        diagnosis = {
            "root_cause": (
                "AI diagnosis temporarily unavailable "
                "because the Gemini API quota has been exhausted."
            ),
            "action": (
                "Preserve the anomaly alert and refer the "
                "machine for operator inspection."
            ),
            "priority": (
                "HIGH" if severity == "critical"
                else "MEDIUM"
            )
        }

    # ------------------------------------------------
    # 4. UPDATE ORCHESTRATOR STATE
    # ------------------------------------------------

    state["diagnosis_result"] = diagnosis

    # ------------------------------------------------
    # 5. SAVE WARNING / CRITICAL DIAGNOSIS
    # ------------------------------------------------

    db = SessionLocal()

    try:

        diag = Diagnosis(
            machine_id=machine_id,
            root_cause=diagnosis["root_cause"],
            recommendation=diagnosis["action"],
            priority=diagnosis["priority"]
        )

        db.add(diag)
        db.commit()

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()

    return state
