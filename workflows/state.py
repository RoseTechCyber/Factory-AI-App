from typing import TypedDict

class FactoryState(TypedDict):
    machine_id: str
    temperature: float
    pressure: float
    vibration: float
    rpm: float

    anomaly_result: dict
    diagnosis_result: dict

    final_report: str
