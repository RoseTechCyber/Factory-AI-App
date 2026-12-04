FROM python:3.11-slim

WORKDIR /api

COPY requirements.txt .

RUN pip install -r requirements.txt

COPY . .

RUN python -m uvicorn api.main:api --host 0.0.0.0 --port $PORT
