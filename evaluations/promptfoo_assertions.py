# promtfoo/promptfoo_assertions.py


# evaluations/promptfoo_assertions.py

import json


def parse_diagnosis(output):
    try:
        return json.loads(output)
    except (json.JSONDecodeError, TypeError):
        return None


def check_priority(output, context):

    diagnosis = parse_diagnosis(output)

    if not diagnosis:
        return {
            "pass": False,
            "reason": "Gemini did not return valid JSON."
        }

    expected = context["vars"]["expected_priority"]
    actual = diagnosis.get("priority", "").upper()

    passed = actual == expected.upper()

    return {
        "pass": passed,
        "reason": (
            f"Expected priority: {expected}; "
            f"Actual priority: {actual}"
        )
    }


def check_root_cause_keywords(output, context):

    diagnosis = parse_diagnosis(output)

    if not diagnosis:
        return {
            "pass": False,
            "reason": "Gemini did not return valid JSON."
        }

    root_cause = diagnosis.get("root_cause", "").lower()

    expected_keywords = json.loads(
    context["vars"]["expected_root_cause_keywords_json"]
    )

    missing = [
        keyword
        for keyword in expected_keywords
        if keyword.lower() not in root_cause
    ]

    passed = len(missing) == 0

    return {
        "pass": passed,
        "reason": (
            "All expected root-cause keywords found."
            if passed
            else f"Missing keywords: {missing}"
        )
    }
