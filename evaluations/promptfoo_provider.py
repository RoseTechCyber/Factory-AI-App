# evaluations/promptfoo_provider.py

import json
import sys
from pathlib import Path

from dotenv import load_dotenv

# Locate the project root
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Make project modules available to Promptfoo
sys.path.insert(0, str(PROJECT_ROOT))

# Load the project's Gemini API key
load_dotenv(PROJECT_ROOT / ".env")

# Reuse the existing Gemini diagnosis function
from tools.llm_diagnosis import diagnose


def call_api(prompt, options, context):

    variables = context.get("vars", {})

    machine_id = variables["machine_id"]
    anomalies = json.loads(variables["anomalies_json"])

    # Call the existing Gemini diagnosis function
    result = diagnose(machine_id, anomalies)

    # Return JSON text for Promptfoo evaluation
    return {
        "output": json.dumps(result, ensure_ascii=False)
    }
