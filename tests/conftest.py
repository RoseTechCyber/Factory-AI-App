# test/conftest.py
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from tools import anomaly as anomaly_module
from agents import diagnosis_agent
from agents import report_agent
from database.models import Base, Machine


# --------------------------------------------------
# 1. Create an isolated in-memory SQLite database
# --------------------------------------------------

@pytest.fixture
def test_engine():

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(bind=engine)

    yield engine

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


# --------------------------------------------------
# 2. Create a reusable test database session
# --------------------------------------------------

@pytest.fixture
def db_session(test_engine):

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine
    )

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.rollback()
        db.close()


# --------------------------------------------------
# 3. Register test machines
# --------------------------------------------------

@pytest.fixture
def seed_machines(db_session):

    machines = [
        Machine(
            machine_id="MX-001",
            machine_name="Mixer Machine",
            location="Plant-A"
        ),
        Machine(
            machine_id="EX-002",
            machine_name="Extruder Machine",
            location="Plant-A"
        ),
        Machine(
            machine_id="CP-003",
            machine_name="Curing Press",
            location="Plant-B"
        ),
        Machine(
            machine_id="CU-004",
            machine_name="Cooling Unit",
            location="Plant-B"
        ),
        Machine(
            machine_id="IS-005",
            machine_name="Inspection System",
            location="Plant-C"
        )
    ]

    db_session.add_all(machines)
    db_session.commit()

    return machines
    
# --------------------------------------------------
# 4. Redirect agent database connections to test DB
# --------------------------------------------------


@pytest.fixture
def isolate_agent_database(monkeypatch, test_engine):

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine
    )

    # Redirect all three agents away from the production database.
    monkeypatch.setattr(
        anomaly_module,
        "SessionLocal",
        TestingSessionLocal
    )

    monkeypatch.setattr(
        diagnosis_agent,
        "SessionLocal",
        TestingSessionLocal
    )

    monkeypatch.setattr(
        report_agent,
        "SessionLocal",
        TestingSessionLocal
    )

    return TestingSessionLocal
