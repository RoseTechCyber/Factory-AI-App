# evaluations/eva.py

from database.session import SessionLocal
from database.models import (
    EvaluationCase,
    EvaluationRun
)

from tools.anomaly import detect_anomalies


db = SessionLocal()

cases = db.query(
    EvaluationCase
).all()

correct = 0
total = len(cases)

for idx, case in enumerate(cases, start=1):

    payload = {
        "machine_id": case.machine_id,
        "temperature": case.temperature,
        "pressure": case.pressure,
        "vibration": case.vibration,
        "rpm": case.rpm,
    }

    result = detect_anomalies(payload)

    actual = result["severity"]

    expected = case.expected_severity

    passed = actual == expected

    if passed:
        correct += 1

    print(f"\nTest {idx}")
    print(f"Machine:  {case.machine_id}")
    print(f"Expected: {expected}")
    print(f"Actual:   {actual}")
    print(f"Pass:     {passed}")

accuracy = (correct / total) * 100

print("\n------------------")
print(f"Accuracy: {accuracy:.2f}%")

run = EvaluationRun(
    accuracy=accuracy,
    passed=correct,
    failed=(total - correct)
)

db.add(run)
db.commit()

print(
    f"Evaluation run saved."
)

print("\n=================")
print(f"Total Cases: {total}")
print(f"Passed:      {correct}")
print(f"Failed:      {total - correct}")
print(f"Accuracy:    {accuracy:.2f}%")
print("=================")
