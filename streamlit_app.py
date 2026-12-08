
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


# ----------------------------------
# API communication
# ----------------------------------
from fastapi import FastAPI

from api.routes import router

def api_request(method, endpoint, payload=None, params=None):



    app = FastAPI(
        title="TireForge Industries-Factory AI API"
    
    )

app.include_router(router)

