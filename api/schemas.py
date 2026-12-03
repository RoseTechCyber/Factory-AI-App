# api/schemas.py

from pydantic import BaseModel


class SensorInput(BaseModel):

    machine_id: str
    temperature: float
    pressure: float
    vibration: float
    rpm: float
