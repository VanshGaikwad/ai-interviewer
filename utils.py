import os

import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader


# Load environment keys once for the project.
load_dotenv()


# Read a secret from the environment and then from Streamlit secrets.
def get_key(name):
    value = os.getenv(name)
    # Accept the key name already used by this project before the PRD rename.
    if not value and name == "BEY_API_KEY":
        value = os.getenv("BEYOND_PRESENCE_API_KEY")
    if value:
        return value
    try:
        value = st.secrets[name]
    except Exception:
        value = ""
    if not value:
        raise Exception(
            f"A required API key is missing. Open your .env file, "
            f"add {name}, and restart the app."
        )
    return value


# Remove unsafe line breaks and spacing for plain one-line text.
def clean_one_line(text, max_length):
    cleaned = " ".join(str(text).split())
    return cleaned[:max_length]


# Read a resume from an uploaded PDF without saving it to disk.
def read_resume(uploaded_file):
    try:
        if not uploaded_file.name.lower().endswith(".pdf"):
            raise Exception(
                "That file is not a PDF. "
                "Please upload your resume as a .pdf file."
            )
        reader = PdfReader(uploaded_file)
        if reader.is_encrypted:
            raise Exception(
                "I couldn't open this PDF. It may be damaged or "
                "password-protected. Please try another file."
            )
        text = "\n".join(
            page.extract_text() or "" for page in reader.pages
        )
    except Exception as error:
        message = str(error)
        if "That file is not a PDF" in message:
            raise
        raise Exception(
            "I couldn't open this PDF. It may be damaged or "
            "password-protected. Please try another file."
        )
    text = text.strip()
    if len(text) < 100:
        raise Exception(
            "I couldn't find any text in this PDF. It may be a "
            "scanned picture. Please upload a PDF where you can "
            "select and copy the text."
        )
    return text[:6000]
