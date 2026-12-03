from tools.anomaly import detect_anomalies


def anomaly_agent(state):

    result = detect_anomalies(
        {
            "machine_id": state["machine_id"],
            "temperature": state["temperature"],
            "pressure": state["pressure"],
            "vibration": state["vibration"],
            "rpm": state["rpm"]
        }
    )

    state["anomaly_result"] = result

    return state
