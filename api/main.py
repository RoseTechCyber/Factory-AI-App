# api/main.py

from fastapi import FastAPI

from api.routes import router

app = FastAPI(
    title="TireForge Industries-Factory AI API"
    
)

app.include_router(router)
