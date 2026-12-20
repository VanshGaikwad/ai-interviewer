# Interview Studio

Practice a role-specific interview based on your resume, then review feedback
and your scorecard.

## Live app

**Try Interview Studio:** <https://ai-interviewer-web.streamlit.app/>

## What it does

- Builds an interview from your target role and uploaded PDF resume.
- Asks eight questions in a realistic sequence: introduction, technical and
  resume-based questions, then HR and role-fit questions.
- Offers text and video interview modes, where available.
- Scores answers and provides resume-fit feedback, missing skills, and a
  suggested project.
- Lets you finish early; questions you did not answer are marked accordingly.

The interview is a practice tool. Its AI-generated score is not a hiring
decision.

## Run locally

You need Python 3.10 or newer. Open a terminal in the project folder.

### macOS

```bash
cd /path/to/ai-interview
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

### Windows PowerShell

```powershell
cd C:\path\to\ai-interview
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
streamlit run app.py
```

If PowerShell prevents environment activation, you can run the virtual
environment's Streamlit executable directly:

```powershell
.\.venv\Scripts\streamlit.exe run app.py
```

Streamlit prints a local URL, usually <http://localhost:8501>.

## API keys

For local use, add the provider keys to `.env`:

```text
GROQ_API_KEY=your_groq_api_key
BEY_API_KEY=your_beyond_presence_api_key
FIREBASE_API_KEY=your_firebase_web_api_key
```

Groq is used to generate questions and feedback. Beyond Presence is used for
the video interviewer. Text mode does not require Beyond Presence. Video
availability depends on the provider account's remaining minutes and service
configuration. Firebase uses this key for Google sign-in.

Never commit `.env` or share API keys. For hosted Streamlit deployments, add
the keys through the app's Streamlit secrets settings instead. The Firebase
web API key is sent to the browser for sign-in, so `.env` keeps it out of the
repository but does not make it private; configure appropriate API
restrictions and Firebase authorized domains.

## Project files

- `app.py` — Streamlit interface and interview flow.
- `ai_helpers.py` — Groq question generation and scoring.
- `avatar.py` — Beyond Presence video and transcript integration.
- `utils.py` — PDF reading and shared helpers.
- `firebase_auth.py` — Google sign-in integration.
- `requirements.txt` — Python dependencies.
