# tests/test_langfuse.py

from dotenv import load_dotenv
from langfuse import get_client

load_dotenv()

langfuse = get_client()

with langfuse.start_as_current_observation(
    as_type="span",
    name="factory-test"
) as span:

    span.update(
        output={"message": "Factory AI test"}
    )

langfuse.flush()

print("Observation sent")