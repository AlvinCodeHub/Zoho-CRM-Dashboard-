import os
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv("ZOHO_CLIENT_ID")
CLIENT_SECRET = os.getenv("ZOHO_CLIENT_SECRET")
REFRESH_TOKEN = os.getenv("ZOHO_REFRESH_TOKEN")
PORTAL_NAME = os.getenv("ZOHO_PORTAL_NAME", "eduverse123")


@st.cache_data(ttl=3500)
def get_access_token():
    url = "https://accounts.zoho.in/oauth/v2/token"
    params = {
        "refresh_token": REFRESH_TOKEN,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type": "refresh_token"
    }
    response = requests.post(url, params=params)
    response.raise_for_status()
    data = response.json()
    if "access_token" not in data:
        raise ValueError(f"Failed to get access token: {data.get('error', 'Unknown error')}")
    return data["access_token"]


@st.cache_data(ttl=60)
def get_projects():
    access_token = get_access_token()
    url = f"https://projectsapi.zoho.in/restapi/portal/{PORTAL_NAME}/projects/"
    headers = {"Authorization": f"Zoho-oauthtoken {access_token}"}
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=60)
def get_timelogs(project_id):
    access_token = get_access_token()
    url = f"https://projectsapi.zoho.in/restapi/portal/{PORTAL_NAME}/projects/{project_id}/logs/"
    headers = {"Authorization": f"Zoho-oauthtoken {access_token}"}
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json()
