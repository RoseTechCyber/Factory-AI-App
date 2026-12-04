FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install -r requirements.txt

COPY . .

RUN python -m uvicorn api.main:app --host 0.0.0.0 --port $PORT

envVars:
      - key: LANGFUSE_PUBLIC_KEY
        value: pk-lf-009065e4-a174-49cf-9973-6f3e82b0cb3b

      - key: LANGFUSE_SECRET_KEY
        value: sk-lf-8a5091b1-a3ef-4589-9604-dd43d0209626

       - key: LANGFUSE_HOST
        value: https://cloud.langfuse.com

