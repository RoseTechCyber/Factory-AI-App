def report_agent(state):

    report = f"""
Factory Health Report

Machine: {state['machine_id']}

Severity:
{state['anomaly_result']['severity']}

Anomalies:
{state['anomaly_result']['anomalies']}

Root Cause:
{state['diagnosis_result']['root_cause']}

Recommended Action:
{state['diagnosis_result']['action']}
"""

    state["final_report"] = report

    return state
