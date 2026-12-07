# evaluations/metrics.py

def summarize_results(passed, total):
    accuracy = (
        round((passed / total) * 100, 2)
        if total > 0
        else 0.0
    )

    return {
        "passed": passed,
        "failed": total - passed,
        "accuracy": accuracy
    }
