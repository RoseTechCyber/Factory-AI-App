# api/routes.py

from fastapi import APIRouter

from api.schemas import SensorInput
from agents.anomaly_agent import detect_anomalies
from workflows.factory_graph import factory_graph
from monitoring.tracing import langfuse


router = APIRouter()


@router.get("/health")
def health():

    return {"status": "healthy"}
    
    
@router.post("/factory-workflow")
def run_factory_workflow(payload: SensorInput):

    workflow_input = {
        "machine_id": payload.machine_id,
        "temperature": payload.temperature,
        "pressure": payload.pressure,
        "vibration": payload.vibration,
        "rpm": payload.rpm,
    }

    trace = langfuse.trace(
        name="factory_workflow",
        input=workflow_input
    )

    try:
        result = factory_graph.invoke(workflow_input)

        trace.update(output=result)

        return result

    except Exception as e:

        trace.update(
            output={"error": str(e)}
        )

        raise

@router.post("/analyze")
def analyze(payload: SensorInput):

    return detect_anomalies(
        payload.model_dump()
    )
