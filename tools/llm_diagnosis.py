# tools/llm_diagnosis.py

import json
import os
import time

from google import genai
from google.genai import errors
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(
    api_key=os.getenv("Gemini_API_Key")
)

PRIMARY_MODEL = os.getenv("MODEL_NAME", "gemini-3-flash")
FALLBACK_MODEL = os.getenv(
    "FALLBACK_MODEL_NAME",
    "gemini-2.5-flash"
)

MAX_RETRIES = 2


def get_priority(anomalies):
    count = len(anomalies)

    if count == 0:
        return "LOW"
    elif count == 1:
        return "MEDIUM"

    return "HIGH"


def safe_diagnosis(anomalies):
    priority = get_priority(anomalies)

    return {
        "root_cause": (
            "AI diagnosis unavailable. "
            "The underlying mechanical cause has not been established."
        ),
        "action": (
            "Manual maintenance inspection required. "
            f"Review detected anomalies: {anomalies}"
        ),
        "priority": priority,
        "diagnosis_status": "fallback",
        "model_used": "none"
    }


def generate_diagnosis(model, prompt):

    for attempt in range(MAX_RETRIES + 1):

        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt
            )

            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            result = json.loads(response.text)

            required_fields = {
                "root_cause",
                "recommended_action",
                "priority"
            }

            if not required_fields.issubset(result):
                raise ValueError("Gemini response is missing required fields.")

            priority = result["priority"].upper()

            if priority not in {"LOW", "MEDIUM", "HIGH"}:
                raise ValueError("Invalid diagnosis priority.")

            return {
                "root_cause": result["root_cause"],
                "action": result["recommended_action"],
                "priority": priority
            }

        except errors.ClientError as exc:
            # Do not retry exhausted quotas or authentication errors.
            if getattr(exc, "code", None) == 429:
                raise

            if getattr(exc, "code", None) in (400, 401, 403):
                raise

            if attempt == MAX_RETRIES:
                raise

            time.sleep(2 ** attempt)

        except errors.ServerError:
            if attempt == MAX_RETRIES:
                raise

            time.sleep(2 ** attempt)

    raise RuntimeError("Diagnosis generation failed.")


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

The priority MUST follow these rules.
Do not increase priority based solely on suspected severity.

Explain likely root causes using detected anomalies as evidence.
Do not invent confirmed mechanical failures.

Keep the response concise.
"""

    models = [PRIMARY_MODEL]

    if FALLBACK_MODEL != PRIMARY_MODEL:
        models.append(FALLBACK_MODEL)

    for model in models:

        try:
            diagnosis = generate_diagnosis(model, prompt)

            diagnosis["diagnosis_status"] = "success"
            diagnosis["model_used"] = model

            return diagnosis

        except Exception as exc:
            print(
                f"Diagnosis failed using {model}: "
                f"{type(exc).__name__}: {exc}"
            )

    return safe_diagnosis(anomalies)
