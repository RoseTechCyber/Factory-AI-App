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

result = json.loads(
    diagnose(
        state["machine_id"],
        anomalies
    )
)



Keep response concise.
"""
diagnosis = {
    "root_cause": result["root_cause"],
    "action": result["recommended_action"]
}
        diag = Diagnosis(
            machine_id=state["machine_id"],
            root_cause=result["root_cause"],
            recommendation=result["recommended_action"],
            priority=result["priority"]
        ) 
    response = client.models.generate_content(
        model=os.getenv(
            "MODEL_NAME",
            "gemini-3.8-flash"
        ),
        contents=prompt,
    )
    
  return response
