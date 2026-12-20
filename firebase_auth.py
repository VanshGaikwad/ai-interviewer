from pathlib import Path

import requests
import streamlit as st

from utils import get_key


FIREBASE_CONFIG = {
    "apiKey": get_key("FIREBASE_API_KEY"),
    "authDomain": "ai-interview-cbf9d.firebaseapp.com",
    "projectId": "ai-interview-cbf9d",
    "storageBucket": "ai-interview-cbf9d.firebasestorage.app",
    "messagingSenderId": "937719510577",
    "appId": "1:937719510577:web:7658a38e5af0ce7a6f0710",
    "measurementId": "G-K0N56CR2FS",
}

_component = st.components.v1.declare_component(
    "firebase_google_auth",
    path=str(Path(__file__).parent / "frontend" / "firebase_auth"),
)


def auth_widget(
    authenticated=False,
    user=None,
    variant="header",
    key="firebase_google_auth",
    observe=True,
):
    return _component(
        config=FIREBASE_CONFIG,
        authenticated=authenticated,
        user=user or {},
        variant=variant,
        observe=observe,
        key=key,
        default=None,
    )


def verify_firebase_token(id_token):
    response = requests.post(
        "https://identitytoolkit.googleapis.com/v1/accounts:lookup",
        params={"key": FIREBASE_CONFIG["apiKey"]},
        json={"idToken": id_token},
        timeout=10,
    )
    if not response.ok:
        raise ValueError("Google sign-in could not be verified. Please sign in again.")

    users = response.json().get("users", [])
    if not users:
        raise ValueError("Google sign-in returned no user. Please try again.")

    firebase_user = users[0]
    return {
        "uid": firebase_user["localId"],
        "email": firebase_user.get("email", ""),
        "name": firebase_user.get("displayName", ""),
        "photo_url": firebase_user.get("photoUrl", ""),
    }
