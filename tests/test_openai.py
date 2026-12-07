# tests/test_openai.py

from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()

print("KEY FOUND:", bool(os.getenv("OPENAI_API_KEY")))

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

response = client.responses.create(
    model="gpt-4o-mini",
    input="Respond with: Factory AI GPT test successful"
)

print(response.output_text)