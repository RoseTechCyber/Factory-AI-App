from langgraph.graph import StateGraph
from workflows.state import FactoryState

from agents.anomaly_agent import anomaly_agent
from agents.diagnosis_agent import diagnosis_agent
from agents.report_agent import report_agent


builder = StateGraph(FactoryState)

builder.add_node(
    "anomaly_agent",
    anomaly_agent
)

builder.add_node(
    "diagnosis_agent",
    diagnosis_agent
)

builder.add_node(
    "report_agent",
    report_agent
)

builder.set_entry_point(
    "anomaly_agent"
)

builder.add_edge(
    "anomaly_agent",
    "diagnosis_agent"
)

builder.add_edge(
    "diagnosis_agent",
    "report_agent"
)

builder.set_finish_point(
    "report_agent"
)

factory_graph = builder.compile()

