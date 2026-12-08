# tools/llm_diagnosis.py

import json
import os

from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(
    api_key=os.getenv("Gemini_API_Key")
)


def diagnose(machine_id, anomalies):

    prompt = f"""
You are a predictive maintenance engineer.

Machine Id:
{machine_id}

Detected anomalies:
{anomalies}


Return ONLY valid JSON:

{{
    "root_cause": "...",
    "recommended_action": "...",
    "priority": "LOW|MEDIUM|HIGH"
}}

Priority classification rules:
- No detected anomalies: LOW.
- Exactly one detected anomaly: MEDIUM.
- Two or more detected anomalies: HIGH.

The priority MUST follow these rules. Do not increase
priority based solely on the suspected seriousness of
the underlying fault.

Explain the likely root cause using the detected
anomalies as evidence. Do not invent confirmed
mechanical failures.

Keep the response concise.

"""

    # Generate diagnosis using Gemini
    response = client.models.generate_content(
        model=os.getenv(
            "MODEL_NAME",
            "gemini-3-flash"
        ),
        contents=prompt,
    )

    # Parse Gemini response
    result = json.loads(response.text)

    # Prepare diagnosis dictionary
    diagnosis = {
        "root_cause": result["root_cause"],
        "action": result["recommended_action"],
        "priority": result["priority"]
    }

    return diagnosis
