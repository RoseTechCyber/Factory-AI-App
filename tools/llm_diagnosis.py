from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv(
        "OPENAI_API_KEY"
    )
)
def diagnose_machine(
    machine_id,
    anomalies
):

    prompt = f"""
You are a predictive maintenance engineer.

Machine:
{machine_id}

Detected anomalies:
{anomalies}

Provide:

1. Root cause
2. Recommended action

Return concise JSON.
"""

    response = client.responses.create(
        model=os.getenv(
            "MODEL_NAME",
            "gpt-4o-mini"
        ),
        input=prompt
    )

    return response.output_text
