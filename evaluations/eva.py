
# evaluations/eva.py

from database.session import SessionLocal
from database.models import EvaluationCase, EvaluationRun
from tools.thresholds import check_thresholds


def run_evaluation():

    db = SessionLocal()

    try:
        cases = db.query(EvaluationCase).all()

        correct = 0
        total = len(cases)

        if total == 0:
            raise ValueError(
                "No evaluation cases found. "
                "Please populate evaluation_cases first."
            )

        for idx, case in enumerate(cases, start=1):

            payload = {
                "temperature": case.temperature,
                "pressure": case.pressure,
                "vibration": case.vibration,
                "rpm": case.rpm,
            }

            anomalies = check_thresholds(
                case.machine_id,
                payload
            )

            if len(anomalies) == 0:
                actual = "healthy"
            elif len(anomalies) == 1:
                actual = "warning"
            else:
                actual = "critical"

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

        run = EvaluationRun(
            accuracy=accuracy,
            passed=correct,
            failed=(total - correct)
        )

        db.add(run)
        db.commit()

        print("\n------------------")
        print(f"Accuracy: {accuracy:.2f}%")

        print("Evaluation run saved.")

        print("\n=================")
        print(f"Total Cases: {total}")
        print(f"Passed:      {correct}")
        print(f"Failed:      {total - correct}")
        print(f"Accuracy:    {accuracy:.2f}%")
        print("=================")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    run_evaluation()
