from database.session import SessionLocal
from database.models import SensorReading

db = SessionLocal()

sample_data = [
    {
        "machine_id": "MX-001",
        "temperature": 135,
        "pressure": 80,
        "vibration": 8.2,
        "rpm": 4900,
    },
    {
        "machine_id": "EX-002",
        "temperature": 210,
        "pressure": 92,
        "vibration": 9.0,
        "rpm": 4700,
    },
]

for row in sample_data:
    db.add(SensorReading(**row))

db.commit()
