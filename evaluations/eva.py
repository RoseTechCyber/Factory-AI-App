import json

from services.anomaly_service import detect_anomalies

with open(
    "evaluations/dataset.json",
    "r"
) as file:
    dataset = json.load(file)

correct = 0
total = len(dataset)

for test_case in dataset:

    result = detect_anomalies(
        test_case["input"]
    )

    if (
        result["severity"]
        ==
        test_case["expected_severity"]
    ):
        correct += 1

accuracy = (
    correct / total
) * 100

print(
    f"Accuracy: {accuracy:.2f}%"
)
