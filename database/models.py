# database/models.py

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime
)

from sqlalchemy.orm import declarative_base

Base = declarative_base()


class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True)
    machine_id = Column(String)
    temperature = Column(Float)
    pressure = Column(Float)
    vibration = Column(Float)
    rpm = Column(Float)
    timestamp = Column(DateTime)
