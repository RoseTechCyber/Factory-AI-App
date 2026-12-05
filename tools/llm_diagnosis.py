# tools/llm_diagnosis.py
import json
import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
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

Keep response concise.
"""

    response = client.models.generate_content(
        model=os.getenv(
            "MODEL_NAME",
            "gemini-3.8-flash"
        ),
        contents=prompt,
    )
    
    result = json.loads(
    response.text
)
