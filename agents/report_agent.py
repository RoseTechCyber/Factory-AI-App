def report_agent(state):

    anomalies = "\n".join(
        f"- {item}"
        for item in state["anomaly_result"]["anomalies"]
    )

    report = f"""
Factory Health Report

Machine: {state['machine_id']}

Severity:
{state['anomaly_result']['severity']}

Anomalies:
{anomalies}

Root Cause:
{state['diagnosis_result']['root_cause']}

Recommended Action:
{state['diagnosis_result']['action']}
"""

    state["final_report"] = report

    return state
