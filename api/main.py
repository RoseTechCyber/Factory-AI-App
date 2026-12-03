# api/main.py

from fastapi import FastAPI

from api.routes import router

app = FastAPI(
    title="Factory AI API for FireForge Industries"
)

app.include_router(router)
