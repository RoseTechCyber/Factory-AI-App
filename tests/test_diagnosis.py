@router.get("/test-trace")
def test_trace():

    trace = langfuse.trace(
        name="hello_factory"
    )

    trace.update(
        output="Langfuse test"
    )

    langfuse.flush()

    return {
        "status": "trace sent"
    }
