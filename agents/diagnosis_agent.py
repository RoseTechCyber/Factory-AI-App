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

    return state
