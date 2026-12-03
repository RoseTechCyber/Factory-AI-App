import os
from dotenv import load_dotenv
load_dotenv()
from langfuse import get_client
langfuse = get_client(
    public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
    secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
    host=os.getenv(
        "LANGFUSE_HOST",
        "https://cloud.langfuse.com"
    ),
)

