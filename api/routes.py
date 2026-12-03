# api/routes.py

from fastapi import APIRouter

from api.schemas import SensorInput
from agents.anomaly_agent import detect_anomalies

router = APIRouter()


@router.get("/health")
def health():

    return {"status": "healthy"}


@router.post("/analyze")
def analyze(payload: SensorInput):

    return detect_anomalies(
        payload.model_dump()
    )
