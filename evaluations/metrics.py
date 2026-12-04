def summarize_results(
    passed,
    total
):

    return {
        "passed": passed,
        "failed": total - passed,
        "accuracy":
            round(
                (passed/total)*100,
                2
            )
    }
