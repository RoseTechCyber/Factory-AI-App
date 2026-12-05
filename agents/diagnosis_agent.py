from database.models import Diagnosis
from database.session import SessionLocal


def diagnosis_agent(state):

    anomalies = state["anomaly_result"]["anomalies"]

    if (
        "temperature exceeds threshold" in anomalies
        and
        "vibration exceeds threshold" in anomalies
    ):

        diagnosis = {
            "root_cause": "Bearing wear likely",
            "action": "Inspect motor bearings"
        }

    elif "temperature exceeds threshold" in anomalies:

        diagnosis = {
            "root_cause": "Cooling issue",
            "action": "Check cooling system"
        }

    else:

        diagnosis = {
            "root_cause": "No major fault identified",
            "action": "Continue monitoring"
        }

    state["diagnosis_result"] = diagnosis

    db = SessionLocal()

    try:

         diag = Diagnosis(
            machine_id=state["machine_id"],
            root_cause=result["root_cause"],
            recommendation=result["recommended_action"],
            priority=result["priority"]
        )

             db.add(diag)
             db.commit()

    finally:

        db.close()

    return state
