
# tools/llm_diagnosis.py

import json
import os
import re
import time
import logging

from google import genai
from google.genai import errors, types
from dotenv import load_dotenv

load_dotenv()

# ----------------------------------
# Logging
# ----------------------------------

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


# ----------------------------------
# Gemini Configuration
# ----------------------------------

API_KEY = (
    os.getenv("Gemini_API_Key")
    or os.getenv("GEMINI_API_KEY")
    or os.getenv("GOOGLE_API_KEY")
)

PRIMARY_MODEL = os.getenv(
    "MODEL_NAME",
    "gemini-3-flash"
)

FALLBACK_MODEL = os.getenv(
    "FALLBACK_MODEL_NAME",
    "gemini-2.5-flash"
)

MAX_RETRIES = 2

client = genai.Client(api_key=API_KEY) if API_KEY else None


# ----------------------------------
# Priority Classification
# ----------------------------------

def get_priority(anomalies):

    count = len(anomalies)

    if count == 0:
        return "LOW"

    if count == 1:
        return "MEDIUM"

    return "HIGH"


# ----------------------------------
# Safe Fallback
# ----------------------------------

def safe_diagnosis(anomalies):

    return {
        "root_cause": (
            "AI diagnosis unavailable. "
            "The underlying mechanical cause "
            "has not been established."
        ),

        "action": (
            "Manual maintenance inspection required. "
            "Review detected anomalies: "
            f"{anomalies}"
        ),

        "priority": get_priority(anomalies),

        "diagnosis_status": "fallback",

        "model_used": "none"
    }


# ----------------------------------
# JSON Response Extraction
# ----------------------------------

def parse_json_response(response):

    if not response.text:
        raise ValueError(
            "Gemini returned an empty response."
        )

    response_text = response.text.strip()

    # Remove Markdown code fences if present.

    response_text = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        response_text,
        flags=re.IGNORECASE
    ).strip()

    result = json.loads(response_text)

    if not isinstance(result, dict):
        raise ValueError(
            "Gemini response must be a JSON object."
        )

    required_fields = [
        "root_cause",
        "recommended_action"
    ]

    for field in required_fields:

        if not isinstance(result.get(field), str):
            raise ValueError(
                f"Missing or invalid field: {field}"
            )

        if not result[field].strip():
            raise ValueError(
                f"Empty diagnosis field: {field}"
            )

    return result


# ----------------------------------
# Gemini Diagnosis Generation
# ----------------------------------

def generate_diagnosis(model, prompt):

    if client is None:
        raise RuntimeError(
            "Gemini API key is missing. "
            "Check your environment configuration."
        )

    for attempt in range(MAX_RETRIES + 1):

        try:

            logger.info(
                "Calling Gemini model: %s | Attempt: %s",
                model,
                attempt + 1
            )

            response = client.models.generate_content(

                model=model,

                contents=prompt,

                config=types.GenerateContentConfig(

                    response_mime_type="application/json",

                    temperature=0.2
                )
            )

            result = parse_json_response(response)

            return {

                "root_cause": result["root_cause"],

                "action": result["recommended_action"],

                # Python controls priority consistently.
                "priority": None
            }

        except errors.ClientError as exc:

            code = getattr(exc, "code", None)

            logger.error(
                "Gemini client error | Model: %s | Code: %s | %s",
                model,
                code,
                exc
            )

            # Authentication, invalid request and
            # exhausted quota errors should not be retried.

            if code in (400, 401, 403, 429):
                raise

            if attempt == MAX_RETRIES:
                raise

            time.sleep(2 ** attempt)

        except errors.ServerError as exc:

            logger.warning(
                "Gemini server error | Model: %s | %s",
                model,
                exc
            )

            if attempt == MAX_RETRIES:
                raise

            time.sleep(2 ** attempt)

        except (ValueError, json.JSONDecodeError) as exc:

            logger.error(
                "Gemini JSON parsing failed | Model: %s | %s",
                model,
                exc
            )

            raise

    raise RuntimeError(
        "Diagnosis generation failed."
    )


# ----------------------------------
# Main Diagnosis Function
# ----------------------------------

def diagnose(machine_id, anomalies):

    prompt = f"""
You are an industrial predictive maintenance engineer
working in a tyre manufacturing factory.

Machine ID:
{machine_id}

Detected anomalies:
{json.dumps(anomalies, indent=2)}

Your task:

1. Analyze the relationship between the detected anomalies.
2. Identify the most plausible underlying mechanical
   or operational cause.
3. Explain the diagnosis using the available sensor evidence.
4. Recommend specific maintenance inspection or corrective actions.
5. Do not invent confirmed mechanical failures.
6. If evidence is insufficient, clearly state that
   further inspection is necessary.

Return a valid JSON object with exactly these fields:

{{
    "root_cause": "Your evidence-based diagnosis",
    "recommended_action": "Specific maintenance recommendation"
}}

Do not include Markdown or additional text.
"""

    models = [PRIMARY_MODEL]

    if FALLBACK_MODEL != PRIMARY_MODEL:
        models.append(FALLBACK_MODEL)

    for model in models:

        try:

            diagnosis = generate_diagnosis(
                model,
                prompt
            )

            return {

                "root_cause": diagnosis["root_cause"],

                "action": diagnosis["action"],

                "priority": get_priority(anomalies),

                "diagnosis_status": "success",

                "model_used": model
            }

        except Exception as exc:

            logger.exception(
                "Diagnosis failed using model: %s | Error: %s",
                model,
                exc
            )

    logger.error(
        "All Gemini models failed. "
        "Returning safe diagnosis fallback."
    )

    return safe_diagnosis(anomalies)
