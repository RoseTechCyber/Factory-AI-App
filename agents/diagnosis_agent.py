from database.models import Diagnosis
from database.session import SessionLocal

from tools.llm_diagnosis import diagnose


def diagnosis_agent(state):

    anomalies = state["anomaly_result"]["anomalies"]

    # Generate structured diagnosis
    diagnosis_result = diagnose(
        state["machine_id"],
        anomalies
    )

    # Extract individual diagnosis fields
    diagnosis = {
        "root_cause": diagnosis_result["root_cause"],
        "action": diagnosis_result["action"],
        "priority": diagnosis_result["priority"]
    }

    # Store diagnosis in orchestrator state
    state["diagnosis_result"] = diagnosis

    # Save diagnosis to database
    db = SessionLocal()

    try:

        diag = Diagnosis(
            machine_id=state["machine_id"],
            root_cause=diagnosis_result["root_cause"],
            recommendation=diagnosis_result["action"],
            priority=diagnosis_result["priority"]
        )

        db.add(diag)
        db.commit()

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()

    return state
