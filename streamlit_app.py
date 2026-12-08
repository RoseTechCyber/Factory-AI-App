
import os
import requests
import streamlit as st
import pandas as pd

# ----------------------------------
# Configuration
# ----------------------------------


st.set_page_config(
    page_title="TireForge Factory AI",
    page_icon="🏭",
    layout="wide"
)


# api/main.py
from fastapi import FastAPI

from api.routes import router

app = FastAPI(
    title="TireForge Factory AI API"
)

app.include_router(router)

