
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

    try:
        response = requests.request(
            method=method,
            url=url,
            json=payload,
            params=params,
            timeout=60
        )

        response.raise_for_status()

        if response.status_code == 204:
            return {}

        return response.json()

    except requests.exceptions.RequestException as error:
        st.error(f"API connection failed: {error}")
        return None

    except ValueError:
        st.error("The API returned an invalid JSON response.")
        return None


