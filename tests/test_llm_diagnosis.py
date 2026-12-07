from tools.llm_diagnosis import diagnose

print(
    diagnose(
        "MX-001",
        [
            "temperature exceeds threshold",
            "vibration exceeds threshold"
        ]
    )
)