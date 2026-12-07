from tools.llm_diagnosis import diagnose

result = diagnose(
    "MX-001",
    [
        "temperature exceeds threshold",
        "vibration exceeds threshold"
    ]
)

print(result)