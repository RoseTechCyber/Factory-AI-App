# database/models.py

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    Text
)

from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class Machine(Base):
    __tablename__ = "machines"

    id = Column(Integer, primary_key=True, index=True)

    machine_id = Column(
        String,
        unique=True,
        nullable=False
    )

    machine_type = Column(
        String,
        nullable=False
    )

    location = Column(
        String,
        nullable=False
    )


class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, index=True)

    machine_id = Column(
        String,
        nullable=False
    )

    temperature = Column(
        Float,
        nullable=False
    )

    pressure = Column(
        Float,
        nullable=False
    )

    vibration = Column(
        Float,
        nullable=False
    )

    rpm = Column(
        Float,
        nullable=False
    )

    timestamp = Column(
        DateTime,
        default=datetime.utcnow
    )


class Anomaly(Base):
    __tablename__ = "anomalies"

    id = Column(Integer, primary_key=True, index=True)

    machine_id = Column(
        String,
        nullable=False
    )

    severity = Column(
        String,
        nullable=False
    )

    details = Column(
        Text,
        nullable=False
    )

    timestamp = Column(
        DateTime,
        default=datetime.utcnow
    )


class Diagnosis(Base):
    __tablename__ = "diagnoses"

    id = Column(Integer, primary_key=True, index=True)

    machine_id = Column(
        String,
        nullable=False
    )

    root_cause = Column(
        Text,
        nullable=False
    )

    recommendation = Column(
        Text,
        nullable=False
    )

    timestamp = Column(
        DateTime,
        default=datetime.utcnow
    )

    priority = Column(
        Text,
        nullable=False
    )
    
class EvaluationCase(Base):
    __tablename__ = "evaluation_cases"

    id = Column(Integer, primary_key=True)

    machine_id = Column(String)

    temperature = Column(Float)
    pressure = Column(Float)
    vibration = Column(Float)
    rpm = Column(Float)

    expected_severity = Column(String)

    expected_root_cause = Column(String)
    
class EvaluationRun(Base):
    __tablename__ = "evaluation_runs"

    id = Column(Integer, primary_key=True)

    accuracy = Column(Float)

    passed = Column(Integer)

    failed = Column(Integer)

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )
    

