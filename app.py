import html

import streamlit as st
import streamlit.components.v1 as components
import requests

from dotenv import load_dotenv

from ai_helpers import (
    make_questions,
    score_interview,
)
from avatar import (
    create_interviewer,
    get_conversation_text,
    get_minutes_left,
)
from utils import read_resume


# Load keys once before any key or API helper is used.
load_dotenv()


st.set_page_config(
    page_title="Interview Studio",
    layout="wide",
)

from firebase_auth import auth_widget, verify_firebase_token


# Start every browser session with a clean set of in-memory values.
def init_state():
    defaults = {
        "step": "home",
        "chat": [],
        "name": "",
        "role": "",
        "resume_text": "",
        "questions": [],
        "mode": "",
        "agent_id": "",
        "answers": [],
        "text_question_index": 0,
        "conversation_text": "",
        "result": None,
        "minutes_left": None,
        "minutes_checked": False,
        "role_input": "",
        "candidate_name_input": "",
        "workspace_target_role": "",
        "workspace_format": "Video",
        "sample_role": "Backend Engineer",
        "user": None,
        "auth_event_id": None,
        "auth_error": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# Remove all session values and return to the first screen.
def start_over():
    user = st.session_state.get("user")
    auth_event_id = st.session_state.get("auth_event_id")
    st.session_state.clear()
    init_state()
    st.session_state.user = user
    st.session_state.auth_event_id = auth_event_id
    st.rerun()


# Show the title and subtitle on every screen.
def show_header():
    is_public_home = st.session_state.step == "landing" or (
        st.session_state.step == "home" and not st.session_state.user
    )
    if is_public_home:
        page_width = "1280px"
    elif st.session_state.step in {"choose", "video"}:
        page_width = "896px"
    else:
        page_width = "768px"
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');
        body, [data-testid="stAppViewContainer"] { font-family: Inter, sans-serif; }
        .stApp { background: #fff; color: #111827; }
        [data-testid="stHeader"], [data-testid="stFooter"], #MainMenu { display:none !important; }
        [data-testid="stMainBlockContainer"] {
            max-width: 1280px; padding: 1.5rem 2rem 3rem;
        }
        h1, h2, h3 { letter-spacing: -0.025em; color: #111827; }
        p, label, [data-testid="stCaptionContainer"] { color: #4b5563; }
        [data-testid="stHeader"] { background: #fff; }
        [data-testid="stSidebar"] { background: #f8fafc; }
        div.stButton > button {
            border-radius: 6px; min-height: 2.75rem; font-weight: 500;
            transition: background-color 120ms ease, border-color 120ms ease;
        }
        div.stButton > button[kind="primary"] {
            background: #2563eb; border-color: #2563eb; color: white;
        }
        div.stButton > button[kind="primary"]:hover {
            background: #1d4ed8; border-color: #1d4ed8; color: white;
        }
        div.stButton > button[kind="secondary"] {
            color:#111827; border-color:#d9deea; background:#fff;
        }
        div[data-testid="stTextInput"] input,
        div[data-testid="stTextArea"] textarea {
            border:1px solid #e2e8f0; border-radius:6px;
        }
        div[data-testid="stTextInput"] input:focus,
        div[data-testid="stTextArea"] textarea:focus {
            border-color:#2563eb; box-shadow:0 0 0 1px #2563eb;
        }
        [data-testid="stMetric"] {
            border: 1px solid #e2e8f0; border-radius: 8px;
            padding: 1rem 1.2rem; background: #fff;
        }
        [data-testid="stProgressBar"] > div > div { background-color: #2563eb; }
        [data-testid="stProgressBar"] {
            height:4px; background:#f1f5f9; border-radius:999px;
        }
        [data-testid="stChatMessage"] {
            border: 1px solid #e2e8f0; border-radius: 8px; background: white;
        }
        [data-testid="stExpander"] {
            border: 1px solid #e2e8f0; border-radius: 8px; background: white;
        }
        [data-testid="stVerticalBlockBorderWrapper"] {
            border-color:#e2e8f0 !important; border-radius:8px !important;
            background:#f8fafc;
        }
        [data-testid="stFileUploader"] section {
            border: 1px dashed #cbd5e1; border-radius: 8px; background: #f8fafc;
        }
        .brandline { display:flex; align-items:center; gap:8px; margin:0; }
        .brandmark {
            display:grid; place-items:center; width:32px; height:32px; border-radius:6px;
            background:#2563eb; color:#fff; font-size:14px; font-weight:600;
        }
        .brandname { color:#111827; font-size:16px; font-weight:600; }
        .topnav {
            display:flex; align-items:center; justify-content:center; gap:28px;
            color:#4b5563; font-size:14px;
        }
        .topnav a { color:inherit; text-decoration:none; }
        .topnav a:hover { color:#111827; }
        .app-header {
            width:100%; padding:0 0 16px; margin-bottom:28px;
            border-bottom:1px solid #e2e8f0;
        }
        .eyebrow {
            color:#4b5563; font-size:13px; font-weight:500;
        }
        .landing-title {
            max-width:520px; margin:0; color:#111827; font-size:clamp(32px,4vw,44px);
            line-height:1.18; letter-spacing:-.75px; font-weight:600;
        }
        .landing-copy { max-width:490px; font-size:16px; line-height:1.55; }
        .landing-privacy {
            max-width:500px; padding-top:16px; margin-top:8px;
            border-top:1px solid #e2e8f0; font-size:14px; line-height:1.55;
        }
        .preview-shell {
            padding:16px; border:1px solid #e2e8f0; border-radius:12px;
            background:#f8fafc;
        }
        .preview-card { overflow:hidden; border:1px solid #e2e8f0; border-radius:8px; background:#fff; }
        .preview-head {
            display:flex; align-items:center; justify-content:space-between; gap:12px;
            padding:16px 20px; border-bottom:1px solid #e2e8f0; font-size:14px;
        }
        .preview-content { padding:24px; }
        .preview-meta { color:#4b5563; font-size:12px; }
        .preview-question { margin:20px 0; color:#111827; font-size:20px; line-height:1.4; font-weight:600; }
        .preview-answer {
            padding:14px; border:1px solid #e2e8f0; border-radius:6px;
            background:#f8fafc; font-size:14px; color:#4b5563;
        }
        .preview-score {
            display:grid; grid-template-columns:repeat(3,1fr); gap:12px;
            padding:16px 20px; border-top:1px solid #e2e8f0; background:#f8fafc;
            font-size:12px; color:#4b5563;
        }
        .preview-score strong { display:block; margin-top:5px; color:#111827; font-size:14px; }
        .step-overview {
            padding-top:28px; margin-top:42px; border-top:1px solid #e2e8f0;
        }
        .step-overview h3 { font-size:16px; margin:5px 0; }
        .step-overview p { margin:0; font-size:14px; line-height:1.5; }
        .workflow-panel {
            padding:24px; border:1px solid #e2e8f0; border-radius:8px; background:#f8fafc;
        }
        .prompt-card {
            display:flex; gap:16px; padding:24px; border:1px solid #e2e8f0;
            border-radius:8px; background:#f8fafc;
        }
        .prompt-mark {
            display:grid; place-items:center; flex:0 0 32px; height:32px;
            border-radius:6px; background:#2563eb; color:#fff;
        }
        .reference-card {
            min-height:100%; padding:24px; border:1px solid #e2e8f0;
            border-radius:8px; background:#f8fafc;
        }
        .progress-label {
            display:flex; justify-content:space-between; align-items:center;
            color:#4b5563; font-size:14px; margin-bottom:8px;
        }
        .section-rule { border-top:1px solid #e2e8f0; padding-top:24px; }
        .video-stage {
            position:relative; overflow:hidden; border:1px solid #e2e8f0;
            border-radius:12px; background:#2563eb;
        }
        .video-overlay {
            position:absolute; inset:auto 0 0; padding:32px; text-align:center;
            color:#fff; background:linear-gradient(transparent,rgba(15,23,42,.92));
        }
        .video-overlay h2 { color:#fff; }
        @media (max-width: 700px) {
            [data-testid="stMainBlockContainer"] { padding:1rem 1rem 2rem; }
            .preview-shell { padding:8px; }
            .preview-content { padding:16px; }
            .preview-score { padding:12px; gap:8px; }
            .topnav { display:none; }
            .st-key-landing_dashboard_header button {
                min-height:42px; padding:0 6px; font-size:11px;
            }
        }
        :root {
            --ink:#111827; --muted:#4b5563; --line:#d9deea;
            --accent:#2563eb; --canvas:#fff; --soft:#eef4ff;
        }
        .stApp { background:var(--canvas); color:var(--ink); }
        [data-testid="stMainBlockContainer"] { padding-top:24px; }
        h1,h2,h3 { color:var(--ink); letter-spacing:-.03em; }
        p,label,[data-testid="stCaptionContainer"] { color:var(--muted); }
        div.stButton > button {
            border-radius:8px; min-height:42px; padding:0 18px;
            font-size:14px; font-weight:600; box-shadow:none;
            color:var(--ink) !important;
        }
        div.stButton > button[kind="primary"] {
            background:var(--accent); border-color:var(--accent);
            color:#fff !important; -webkit-text-fill-color:#fff;
        }
        div.stButton > button[kind="primary"]:hover {
            background:#1d4ed8; border-color:#1d4ed8;
            color:#fff !important; -webkit-text-fill-color:#fff;
        }
        div.stButton > button[kind="primary"]:disabled {
            background:#dbeafe !important; border-color:#bfdbfe !important;
            color:#1e3a8a !important; -webkit-text-fill-color:#1e3a8a !important;
            opacity:1; cursor:not-allowed;
        }
        div.stButton > button[kind="secondary"] {
            color:var(--ink) !important; border-color:var(--line); background:#fff;
        }
        div.stButton > button:focus-visible {
            outline:3px solid #93c5fd; outline-offset:2px;
        }
        .st-key-header_brand_home button {
            display:flex; align-items:center; gap:8px; min-height:40px;
            padding:0 6px; border:0 !important; background:transparent !important;
            color:var(--ink) !important; font-size:15px; font-weight:600;
            box-shadow:none !important;
        }
        .st-key-header_brand_home button::before {
            content:"IS"; display:grid; place-items:center; flex:0 0 32px;
            width:32px; height:32px; border-radius:8px;
            background:var(--accent); color:#fff; font-size:13px; font-weight:700;
        }
        .st-key-header_brand_home button:hover {
            border:0 !important; background:#f8fafc !important;
        }
        .st-key-landing_dashboard_header button {
            min-height:48px; padding:0 18px; font-size:14px;
            white-space:nowrap;
        }
        .st-key-hero_dashboard button,
        .st-key-footer_dashboard button {
            min-height:52px; padding:0 24px; font-size:15px;
            white-space:nowrap;
        }
        div[data-testid="stTextInput"] input,
        div[data-testid="stTextArea"] textarea {
            min-height:44px; border:1px solid var(--line); border-radius:8px;
            background:#fff; color:var(--ink);
        }
        div[data-testid="stTextInput"] input:focus,
        div[data-testid="stTextArea"] textarea:focus {
            border-color:var(--accent); box-shadow:0 0 0 1px var(--accent);
        }
        [data-testid="stVerticalBlockBorderWrapper"] {
            border:1px solid var(--line) !important; border-radius:10px !important;
            background:#fff;
        }
        [data-testid="stMetric"] {
            border:1px solid var(--line); border-radius:10px;
            background:#fff; box-shadow:none;
        }
        [data-testid="stProgressBar"] > div > div { background:var(--accent); }
        .brandmark { background:var(--accent); border-radius:8px; }
        .brandname { color:var(--ink); font-size:15px; letter-spacing:-.01em; }
        .topnav { color:var(--muted); font-size:13px; gap:24px; }
        .landing-title {
            max-width:490px; font-size:clamp(34px,4vw,46px) !important;
            line-height:1.08; letter-spacing:-1.6px !important; font-weight:600;
        }
        .landing-copy { max-width:470px; font-size:16px; line-height:1.65; }
        .landing-privacy { color:var(--muted); border-color:var(--line); font-size:13px; }
        .preview-shell {
            padding:14px; border-color:var(--line); border-radius:12px;
            background:#fff; box-shadow:0 16px 44px rgba(20,36,58,.08);
        }
        .preview-card { border-color:var(--line); border-radius:8px; }
        .preview-head { padding:14px 18px; color:var(--ink); }
        .preview-content { padding:20px; }
        .preview-meta { color:var(--muted); letter-spacing:.04em; font-size:11px; }
        .preview-question { font-size:18px; font-weight:550; line-height:1.5; }
        .preview-answer { color:var(--muted); border-color:var(--line); background:#f7f9fc; }
        .preview-score { background:#f7f9fc; border-color:var(--line); }
        .preview-score strong { font-weight:600; }
        .step-overview { border-color:var(--line); }
        .step-overview h3 { font-weight:600; color:var(--ink); }
        .prompt-card { padding:22px; background:#fff; border-color:var(--line); }
        .prompt-mark { background:var(--soft); color:var(--accent); }
        .section-rule { border-color:var(--line); color:var(--muted); }
        [data-testid="stFileUploader"] section {
            border-color:#b9c9dd; background:#f9fbfd; border-radius:8px;
        }
        html { scroll-behavior:smooth; scroll-padding-top:88px; }
        .home-nav-links a, .nav-sample {
            color:#475569; font-size:13px; font-weight:550;
            text-decoration:none; transition:color .16s ease;
        }
        .home-nav-links a:hover, .nav-sample:hover { color:#2563eb; }
        .home-desktop-links {
            display:flex; align-items:center; justify-content:center;
            gap:clamp(12px,1.8vw,26px); white-space:nowrap;
        }
        .home-mobile-menu { display:none; }
        .nav-sample {
            display:inline-flex; min-height:40px; align-items:center;
            justify-content:center; padding:0 12px; white-space:nowrap;
        }
        [data-testid="stHorizontalBlock"]:has(.home-navbar-brand) {
            position:sticky; top:0; z-index:999; align-items:center;
            padding:10px 0; margin:0 0 42px;
            border-bottom:1px solid rgba(226,232,240,.86);
            background:rgba(255,255,255,.91);
            backdrop-filter:blur(16px); -webkit-backdrop-filter:blur(16px);
        }
        [data-testid="stHorizontalBlock"]:has(.home-navbar-brand) [data-testid="stVerticalBlock"] {
            justify-content:center;
        }
        [data-testid="stHorizontalBlock"]:has(.home-navbar-brand)
            [data-testid="stHorizontalBlock"] { align-items:center; }
        [data-testid="stHorizontalBlock"]:has(.hero-visual-backdrop) {
            position:relative; isolation:isolate;
        }
        [data-testid="stHorizontalBlock"]:has(.home-navbar-brand) iframe {
            display:block; min-width:154px;
        }
        [data-testid="stLayoutWrapper"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] .final-cta-title) iframe {
            display:block; min-width:154px;
        }
        [data-testid="stLayoutWrapper"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] > [data-testid="stRadio"]) {
            position:relative; overflow:hidden; padding:0;
            border:1px solid #dfe6f2 !important; border-radius:22px !important;
            background:rgba(255,255,255,.94);
            box-shadow:0 24px 70px rgba(30,64,175,.12),0 4px 14px rgba(15,23,42,.04);
        }
        [data-testid="stLayoutWrapper"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] > [data-testid="stRadio"])::before {
            position:absolute; inset:0 0 auto; height:170px; z-index:0;
            background:radial-gradient(ellipse at 75% 0%,rgba(79,70,229,.13),transparent 66%);
            content:""; pointer-events:none;
        }
        [data-testid="stLayoutWrapper"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] > [data-testid="stRadio"])
            [data-testid="stVerticalBlock"] { position:relative; z-index:1; gap:0; }
        [data-testid="stLayoutWrapper"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] > [data-testid="stRadio"])
            [data-testid="stRadio"] { padding:18px 22px 10px; }
        [data-testid="stLayoutWrapper"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] > [data-testid="stRadio"])
            [data-testid="stRadio"] > label { display:none; }
        [data-testid="stLayoutWrapper"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] > [data-testid="stRadio"])
            [data-testid="stRadioGroup"] { gap:6px; flex-wrap:wrap; }
        [data-testid="stLayoutWrapper"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] > [data-testid="stRadio"])
            [data-testid="stRadioOption"] {
            display:inline-flex; min-height:32px; align-items:center;
            padding:5px 10px; border:1px solid #e2e8f0;
            border-radius:999px; background:#fff; color:#475569;
            font-size:11px; font-weight:600; transition:all .16s ease;
        }
        [data-testid="stLayoutWrapper"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] > [data-testid="stRadio"])
            [data-testid="stRadioOption"] > div > div:first-child { display:none; }
        [data-testid="stLayoutWrapper"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] > [data-testid="stRadio"])
            [data-testid="stRadioOption"][data-selected="true"] {
            border-color:#bfdbfe; background:#eff6ff; color:#1d4ed8;
        }
        .session-preview-title {
            margin:0; color:#0f172a; font-size:13px; font-weight:650;
        }
        .session-preview-content { padding:0 22px 20px; }
        .session-preview-bar {
            display:flex; align-items:center; justify-content:space-between;
            gap:12px; padding:15px 0 13px; border-bottom:1px solid #eef2f7;
        }
        .session-preview-label {
            color:#64748b; font-size:10px; font-weight:700;
            letter-spacing:.09em; text-transform:uppercase;
        }
        .session-live {
            display:inline-flex; align-items:center; gap:7px; padding:6px 9px;
            border:1px solid #dbeafe; border-radius:999px;
            background:#eff6ff; color:#1d4ed8; font-size:10px; font-weight:700;
        }
        .session-live-dot {
            width:6px; height:6px; border-radius:50%;
            background:#2563eb; box-shadow:0 0 0 3px rgba(37,99,235,.12);
        }
        .session-progress {
            display:flex; align-items:center; gap:13px; margin:16px 0 18px;
        }
        .session-progress-track {
            height:5px; flex:1; overflow:hidden; border-radius:999px; background:#e9eef6;
        }
        .session-progress-fill {
            height:100%; width:38%; border-radius:inherit;
            background:linear-gradient(90deg,#2563eb,#4f46e5);
        }
        .session-progress-count {
            color:#475569; font-size:11px; font-variant-numeric:tabular-nums;
            font-weight:650; white-space:nowrap;
        }
        .session-question {
            margin:0 0 15px; color:#0f172a; font-size:clamp(17px,1.7vw,21px);
            font-weight:620; letter-spacing:-.035em; line-height:1.42;
        }
        .session-cue {
            display:flex; gap:11px; padding:12px 13px; border:1px solid #e5eaf2;
            border-radius:12px; background:#f8fafc; color:#475569;
            font-size:12px; line-height:1.55;
        }
        .session-cue-icon { flex:0 0 18px; color:#4f46e5; }
        .session-rubric {
            display:grid; grid-template-columns:repeat(3,minmax(0,1fr));
            gap:10px; margin-top:17px;
        }
        .rubric-item { min-width:0; padding:10px; border:1px solid #e8edf5; border-radius:11px; }
        .rubric-label {
            display:flex; align-items:center; justify-content:space-between; gap:4px;
            color:#475569; font-size:10px; font-weight:650;
        }
        .rubric-value { color:#0f172a; font-variant-numeric:tabular-nums; }
        .rubric-track { height:4px; margin-top:9px; border-radius:99px; background:#edf1f7; }
        .rubric-fill { height:100%; border-radius:inherit; background:#4f46e5; }
        .session-preview-note {
            margin-top:12px; color:#94a3b8; font-size:9px; line-height:1.45;
        }
        .home-eyebrow {
            display:inline-flex; align-items:center; gap:8px; padding:7px 10px;
            border:1px solid #dbeafe; border-radius:999px;
            background:#eff6ff; color:#1d4ed8; font-size:11px;
            font-weight:700; letter-spacing:.055em;
        }
        .home-eyebrow-dot { width:6px; height:6px; border-radius:50%; background:#2563eb; }
        .home-hero-title {
            max-width:620px; margin:20px 0 17px; color:#0f172a;
            font-size:clamp(43px,5.2vw,68px); font-weight:680;
            letter-spacing:-.065em; line-height:1.02;
        }
        .home-hero-copy {
            max-width:540px; margin:0; color:#475569; font-size:17px;
            line-height:1.7; letter-spacing:-.01em;
        }
        .hero-secondary-link {
            display:inline-flex; min-height:48px; align-items:center; padding:0 14px;
            color:#334155; font-size:13px; font-weight:650; text-decoration:none;
        }
        .hero-secondary-link:hover { color:#2563eb; }
        .home-trust-row {
            display:flex; flex-wrap:wrap; align-items:center; gap:8px;
            margin-top:17px; color:#64748b; font-size:11px; line-height:1.5;
        }
        .home-trust-row span { display:inline-flex; align-items:center; gap:6px; }
        .home-trust-separator { color:#cbd5e1; }
        .hero-visual-backdrop {
            position:absolute; inset:-45px -35px -45px 10%; z-index:0;
            background-image:radial-gradient(circle at 50% 40%,rgba(79,70,229,.13),transparent 58%),
                radial-gradient(#c7d2fe .8px,transparent .8px);
            background-size:auto,16px 16px; mask-image:linear-gradient(90deg,transparent,#000 22%,#000 82%,transparent);
            pointer-events:none;
        }
        .home-section { margin-top:clamp(70px,9vw,120px); scroll-margin-top:100px; }
        .home-section-kicker {
            margin:0 0 10px; color:#2563eb; font-size:11px;
            font-weight:750; letter-spacing:.1em; text-transform:uppercase;
        }
        .home-section-title {
            max-width:720px; margin:0; color:#0f172a; font-size:clamp(30px,4vw,44px);
            font-weight:650; letter-spacing:-.055em; line-height:1.1;
        }
        .home-section-copy {
            max-width:650px; margin:13px 0 0; color:#64748b;
            font-size:15px; line-height:1.7;
        }
        .role-strip {
            display:flex; flex-wrap:wrap; align-items:center; justify-content:center;
            gap:10px; padding:22px 0; margin-top:54px;
            border-top:1px solid #e8edf4; border-bottom:1px solid #e8edf4;
        }
        .role-strip-label {
            margin-right:6px; color:#64748b; font-size:11px;
            font-weight:700; letter-spacing:.08em; text-transform:uppercase;
        }
        .role-chip {
            padding:8px 12px; border:1px solid #e2e8f0; border-radius:999px;
            background:#fff; color:#334155; font-size:12px; font-weight:600;
        }
        .home-bento {
            display:grid; grid-template-columns:repeat(12,minmax(0,1fr));
            gap:16px; margin-top:30px;
        }
        .bento-card {
            position:relative; min-height:235px; overflow:hidden;
            padding:24px; border:1px solid #e2e8f0; border-radius:18px;
            background:linear-gradient(145deg,#fff,#fbfdff);
            transition:transform .2s ease, box-shadow .2s ease, border-color .2s ease;
        }
        .bento-card:hover {
            transform:translateY(-3px); border-color:#cbd5e1;
            box-shadow:0 16px 36px rgba(15,23,42,.07);
        }
        .bento-card:first-child, .bento-card:last-child { grid-column:span 7; }
        .bento-card:nth-child(2), .bento-card:nth-child(3) { grid-column:span 5; }
        .bento-icon {
            display:grid; width:38px; height:38px; place-items:center;
            border:1px solid #dbeafe; border-radius:12px;
            background:#eff6ff; color:#2563eb;
        }
        .bento-card h3 {
            margin:18px 0 7px; color:#0f172a; font-size:17px;
            font-weight:650; letter-spacing:-.03em;
        }
        .bento-card p { max-width:450px; margin:0; color:#64748b; font-size:13px; line-height:1.65; }
        .mini-tags { display:flex; flex-wrap:wrap; gap:7px; margin-top:17px; }
        .mini-tag { padding:6px 9px; border:1px solid #e2e8f0; border-radius:8px; color:#475569; font-size:10px; font-weight:600; }
        .mini-progress-list { display:grid; gap:9px; max-width:260px; margin-top:16px; }
        .mini-progress-row { display:flex; align-items:center; gap:8px; color:#64748b; font-size:10px; }
        .mini-progress-track { height:5px; flex:1; border-radius:99px; background:#edf1f7; }
        .mini-progress-fill { height:100%; border-radius:inherit; background:#4f46e5; }
        .mini-score-row { display:flex; flex-wrap:wrap; gap:8px; margin-top:17px; }
        .mini-score {
            padding:8px 10px; border:1px solid #e2e8f0; border-radius:10px;
            background:#fff; color:#475569; font-size:10px; font-weight:600;
        }
        .mini-score strong { display:block; margin-top:4px; color:#0f172a; font-size:14px; }
        .privacy-note {
            display:flex; align-items:flex-start; gap:12px; max-width:450px;
            padding:14px; margin-top:17px; border:1px solid #dbeafe;
            border-radius:12px; background:#f8fbff; color:#475569;
            font-size:11px; line-height:1.55;
        }
        .workflow-grid {
            position:relative; display:grid; grid-template-columns:repeat(3,minmax(0,1fr));
            gap:22px; margin-top:32px;
        }
        .workflow-grid::before {
            position:absolute; top:21px; right:14%; left:14%; height:1px;
            background:linear-gradient(90deg,#bfdbfe,#c7d2fe); content:"";
        }
        .workflow-step { position:relative; padding:0 18px 0 0; }
        .workflow-number {
            display:grid; width:42px; height:42px; place-items:center;
            border:1px solid #bfdbfe; border-radius:13px; background:#eff6ff;
            color:#2563eb; font-size:12px; font-variant-numeric:tabular-nums; font-weight:750;
        }
        .workflow-step h3 { margin:20px 0 8px; color:#0f172a; font-size:17px; letter-spacing:-.03em; }
        .workflow-step p { max-width:300px; margin:0; color:#64748b; font-size:13px; line-height:1.7; }
        [data-testid="stLayoutWrapper"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] .sample-feedback-title) {
            padding:24px; border:1px solid #e2e8f0 !important;
            border-radius:20px !important; background:#fff;
            box-shadow:0 18px 50px rgba(15,23,42,.055);
        }
        .feedback-label {
            display:inline-flex; padding:6px 9px; border-radius:999px;
            background:#ecfdf5; color:#047857; font-size:10px; font-weight:750;
            letter-spacing:.05em; text-transform:uppercase;
        }
        .feedback-score {
            display:flex; align-items:baseline; gap:5px; margin:14px 0 4px;
            color:#0f172a; font-size:42px; font-variant-numeric:tabular-nums;
            font-weight:700; letter-spacing:-.06em;
        }
        .feedback-score small { color:#64748b; font-size:13px; font-weight:550; letter-spacing:0; }
        .feedback-row {
            display:flex; gap:12px; padding:15px 0;
            border-top:1px solid #eef2f7; color:#475569; font-size:12px; line-height:1.6;
        }
        .feedback-row strong { display:block; margin-bottom:3px; color:#0f172a; font-size:12px; }
        .feedback-check {
            display:grid; width:22px; height:22px; flex:0 0 22px;
            place-items:center; border-radius:7px; background:#eff6ff; color:#2563eb;
        }
        [data-testid="stExpander"] {
            margin-bottom:8px; border:1px solid #e2e8f0;
            border-radius:12px; background:#fff;
        }
        [data-testid="stExpander"] summary { color:#0f172a; font-size:13px; font-weight:600; }
        [data-testid="stLayoutWrapper"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] .final-cta-title) {
            overflow:hidden; padding:0; border:0 !important; border-radius:22px !important;
            background:linear-gradient(120deg,#0f172a,#172554 63%,#312e81);
            box-shadow:0 20px 60px rgba(30,41,59,.18);
        }
        [data-testid="stLayoutWrapper"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] .final-cta-title)
            > [data-testid="stVerticalBlock"] { padding:clamp(24px,5vw,52px); }
        [data-testid="stLayoutWrapper"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] .final-cta-title)
            [data-testid="stHorizontalBlock"] { align-items:center; }
        .final-cta-content {
            display:grid; grid-template-columns:1fr auto; align-items:center;
            gap:24px; padding:clamp(24px,5vw,52px);
        }
        .final-cta-title {
            margin:0; color:#fff; font-size:clamp(26px,4vw,38px);
            font-weight:650; letter-spacing:-.05em; line-height:1.1;
        }
        .final-cta-copy { margin:10px 0 0; color:#cbd5e1; font-size:13px; line-height:1.6; }
        .footer-grid {
            display:grid; grid-template-columns:2fr repeat(3,1fr);
            gap:30px; padding:38px 0 24px; margin-top:76px;
            border-top:1px solid #e2e8f0;
        }
        .footer-brand { color:#0f172a; font-size:14px; font-weight:700; }
        .footer-summary { max-width:290px; margin:12px 0 0; color:#64748b; font-size:12px; line-height:1.65; }
        .footer-heading { margin:0 0 12px; color:#0f172a; font-size:11px; font-weight:700; }
        .footer-links { display:grid; gap:9px; }
        .footer-links a { color:#64748b; font-size:11px; text-decoration:none; }
        .footer-links a:hover { color:#2563eb; }
        .footer-bottom {
            display:flex; flex-wrap:wrap; justify-content:space-between; gap:12px;
            padding-top:16px; border-top:1px solid #eef2f7;
            color:#94a3b8; font-size:10px;
        }
        .tabular { font-variant-numeric:tabular-nums; }
        @media (max-width: 900px) {
            [data-testid="stHorizontalBlock"]:has(.home-navbar-brand) {
                margin-bottom:30px;
            }
            .home-hero-title { font-size:clamp(40px,7vw,58px); }
            .bento-card:first-child, .bento-card:last-child,
            .bento-card:nth-child(2), .bento-card:nth-child(3) { grid-column:span 6; }
        }
        @media (max-width: 700px) {
            [data-testid="stMainBlockContainer"] { padding:10px 18px 36px; }
            [data-testid="stHorizontalBlock"]:has(.home-navbar-brand) {
                position:relative; display:grid;
                grid-template-columns:36px 52px minmax(0,1fr) !important;
                gap:8px; margin-bottom:26px;
            }
            [data-testid="stHorizontalBlock"]:has(.home-navbar-brand)
                > [data-testid="stColumn"]:nth-child(1) {
                    grid-column:1; width:auto !important; min-width:0;
                }
            [data-testid="stHorizontalBlock"]:has(.home-navbar-brand)
                > [data-testid="stColumn"]:nth-child(2) {
                    grid-column:2; width:auto !important; min-width:0;
                }
            [data-testid="stHorizontalBlock"]:has(.home-navbar-brand)
                > [data-testid="stColumn"]:nth-child(3) {
                    grid-column:3; width:auto !important; min-width:0;
                }
            .home-navbar-brand .brandname { display:none; }
            .home-desktop-links { display:none; }
            .home-mobile-menu { position:relative; display:block; }
            .home-mobile-menu summary {
                padding:8px 10px; border:1px solid #e2e8f0; border-radius:9px;
                color:#334155; font-size:12px; font-weight:650; list-style:none;
                cursor:pointer;
            }
            .home-mobile-menu summary::-webkit-details-marker { display:none; }
            .home-mobile-links {
                position:absolute; top:42px; right:0; z-index:10;
                display:grid; min-width:150px; gap:12px; padding:14px;
                border:1px solid #e2e8f0; border-radius:12px;
                background:#fff; box-shadow:0 12px 28px rgba(15,23,42,.12);
            }
            .nav-sample { display:none; }
            [data-testid="stHorizontalBlock"]:has(.home-navbar-brand)
                [data-testid="stHorizontalBlock"]:has(.nav-sample) {
                display:grid; grid-template-columns:minmax(0,1fr) !important;
            }
            [data-testid="stHorizontalBlock"]:has(.home-navbar-brand)
                [data-testid="stHorizontalBlock"]:has(.nav-sample)
                > [data-testid="stColumn"]:has(.nav-sample) { display:none; }
            [data-testid="stHorizontalBlock"]:has(.home-navbar-brand)
                [data-testid="stHorizontalBlock"]:has(.nav-sample)
                > [data-testid="stColumn"]:last-child { width:100% !important; min-width:0; }
            [data-testid="stHorizontalBlock"]:has(.home-navbar-brand) iframe {
                width:100%; min-width:0;
            }
            .home-hero-title { margin-top:15px; font-size:clamp(40px,11vw,54px); }
            .home-hero-copy { font-size:15px; }
            .hero-visual-backdrop { inset:-20px -15px -24px; }
            [data-testid="stLayoutWrapper"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] > [data-testid="stRadio"]) [data-testid="stRadio"] {
                padding:15px 16px 8px;
            }
            .session-preview-content { padding:0 16px 16px; }
            .session-rubric { gap:6px; }
            .rubric-item { padding:8px 7px; }
            .rubric-label { font-size:9px; }
            .role-strip { justify-content:flex-start; gap:7px; margin-top:34px; }
            .role-strip-label { flex-basis:100%; }
            .home-bento { grid-template-columns:1fr; gap:12px; }
            .bento-card:first-child, .bento-card:last-child,
            .bento-card:nth-child(2), .bento-card:nth-child(3) {
                grid-column:auto; min-height:210px; padding:20px;
            }
            .workflow-grid { grid-template-columns:1fr; gap:24px; }
            .workflow-grid::before { top:22px; bottom:22px; left:20px; width:1px; height:auto; }
            .workflow-step { padding-left:58px; }
            .workflow-number { position:absolute; top:0; left:0; }
            .workflow-step h3 { margin-top:4px; }
            [data-testid="stLayoutWrapper"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] .sample-feedback-title) { padding:18px; }
            [data-testid="stLayoutWrapper"]:has(> [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] .final-cta-title)
                > [data-testid="stVerticalBlock"] { padding:22px; }
            .footer-grid { grid-template-columns:repeat(2,minmax(0,1fr)); gap:24px; margin-top:56px; }
            .footer-grid > :first-child { grid-column:1 / -1; }
        }
        @media (prefers-reduced-motion: reduce) {
            html { scroll-behavior:auto; }
            *, *::before, *::after {
                scroll-behavior:auto !important; animation-duration:.01ms !important;
                animation-iteration-count:1 !important; transition-duration:.01ms !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    if is_public_home:
        brand_column, links_column, actions_column = st.columns(
            [1.15, 2.2, 1.65],
            gap="medium",
            vertical_alignment="center",
        )
        with brand_column:
            if st.session_state.user:
                if st.button(
                    "Interview Studio",
                    key="header_brand_home",
                    type="secondary",
                ):
                    st.session_state.step = "landing"
                    st.rerun()
            else:
                st.markdown(
                    '<div class="brandline home-navbar-brand">'
                    '<span class="brandmark" aria-hidden="true">IS</span>'
                    '<span class="brandname">Interview Studio</span></div>',
                    unsafe_allow_html=True,
                )
        with links_column:
            st.markdown(
                '<nav class="home-nav-links" aria-label="Main navigation">'
                '<div class="home-desktop-links">'
                '<a href="#how-it-works">How it works</a>'
                '<a href="#roles">Roles</a>'
                '<a href="#feedback">Feedback</a>'
                '<a href="#privacy">Privacy</a></div>'
                '<details class="home-mobile-menu"><summary>Menu</summary>'
                '<div class="home-mobile-links">'
                '<a href="#how-it-works">How it works</a>'
                '<a href="#roles">Roles</a><a href="#feedback">Feedback</a>'
                '<a href="#privacy">Privacy</a></div></details></nav>',
                unsafe_allow_html=True,
            )
        with actions_column:
            if st.session_state.user:
                dashboard_column, auth_column = st.columns(
                    [1.2, 1],
                    gap="small",
                    vertical_alignment="center",
                )
                with dashboard_column:
                    if st.button(
                        "Go to dashboard",
                        key="landing_dashboard_header",
                        type="primary",
                        use_container_width=True,
                    ):
                        st.session_state.step = "home"
                        st.rerun()
                with auth_column:
                    auth_event = auth_widget(
                        authenticated=True,
                        user=st.session_state.user,
                        key="firebase_google_auth_header",
                    )
            else:
                sample_column, auth_column = st.columns(
                    [0.8, 1.5],
                    gap="small",
                    vertical_alignment="center",
                )
                with sample_column:
                    st.markdown(
                        '<a class="nav-sample" href="#sample-feedback">Try sample</a>',
                        unsafe_allow_html=True,
                    )
                with auth_column:
                    auth_event = auth_widget(
                        authenticated=False,
                        variant="primary",
                        key="firebase_google_auth_header",
                    )
            handle_auth_event(auth_event)
        return

    st.markdown(
        "<style>[data-testid='stMainBlockContainer']{max-width:"
        + page_width
        + ";}</style>",
        unsafe_allow_html=True,
    )
    with st.container():
        if st.button(
            "Interview Studio",
            key="header_brand_home",
            type="secondary",
        ):
            st.session_state.step = "landing"
            st.rerun()
    steps = {
        "home": ("Your workspace", 0.0),
        "name": ("Your profile", 0.1),
        "role": ("Your profile", 0.2),
        "resume": ("Resume", 0.4),
        "choose": ("Interview setup", 0.6),
        "text": ("Interview", 0.8),
        "wrapup": ("Interview", 0.95),
        "video": ("Interview", 0.8),
        "scoring": ("Your report", 0.95),
        "scorecard": ("Your report", 1.0),
    }
    if st.session_state.step != "home":
        label, progress = steps.get(st.session_state.step, ("Interview", 0.1))
        progress_label, progress_action = st.columns([5, 1])
        progress_label.caption(f"{label} · 8 questions · about 10 minutes")
        if progress_action.button("Start over", key="header_start_over"):
            start_over()
        st.progress(progress)


def handle_auth_event(auth_event):
    if not isinstance(auth_event, dict):
        return
    event_id = auth_event.get("eventId")
    if event_id == st.session_state.auth_event_id:
        return
    st.session_state.auth_event_id = event_id
    if auth_event.get("event") == "signed_out":
        st.session_state.user = None
        st.session_state.step = "home"
        st.rerun()
        return
    if auth_event.get("event") == "signed_in":
        try:
            st.session_state.user = verify_firebase_token(
                auth_event["idToken"]
            )
            st.session_state.auth_error = ""
            st.session_state.step = "home"
            st.rerun()
        except (KeyError, ValueError, requests.RequestException) as error:
            st.session_state.user = None
            st.session_state.auth_error = str(error)


def show_home_screen():
    show_header()
    if st.session_state.auth_error:
        st.error(st.session_state.auth_error)
    if st.session_state.user and st.session_state.step != "landing":
        user = st.session_state.user
        greeting_name = html.escape(
            user.get("name") or user.get("email", "there").split("@")[0]
        )
        st.markdown(
            f"""
            <div style="max-width:760px;margin:30px auto 24px">
              <p class="eyebrow">YOUR WORKSPACE</p>
              <h1 class="landing-title" style="font-size:36px">Welcome back, {greeting_name}.</h1>
              <p class="landing-copy">Set up a focused practice session. Your role and resume help shape the questions.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.container(border=True):
            role_column, mode_column = st.columns([1.2, 1])
            with role_column:
                target_role = st.text_input(
                    "Role you’re preparing for",
                    placeholder="e.g. AI Engineer, Software Developer",
                    key="workspace_target_role",
                )
            with mode_column:
                selected_format = st.radio(
                    "Interview format",
                    ("Video", "Text"),
                    horizontal=True,
                    key="workspace_format",
                )
            st.markdown(
                '<div class="section-rule">Eight focused questions · about 10 minutes · '
                'your answers are evaluated when you finish.</div>',
                unsafe_allow_html=True,
            )
            if st.button(
                "Continue to resume  →",
                type="primary",
                use_container_width=False,
                disabled=not target_role.strip(),
            ):
                st.session_state.name = (
                    user.get("name")
                    or user.get("email", "Candidate").split("@")[0]
                )
                st.session_state.role = target_role.strip()[:60]
                st.session_state.mode = selected_format.lower()
                st.session_state.step = "resume"
                st.rerun()
        st.markdown(
            '<p style="font-size:13px;margin-top:24px">Your resume is used to prepare '
            'this session and is not stored by the app.</p>',
            unsafe_allow_html=True,
        )
        return

    role_options = ("Backend Engineer", "Frontend", "Product", "System Design")
    role_preview = {
        "Backend Engineer": {
            "question": "Tell me about a time you improved a system’s reliability. What changed after your work?",
            "cue": "Set the context, explain the trade-off you made, and quantify the impact where you can.",
            "rubric": (82, 71, 88),
        },
        "Frontend": {
            "question": "Describe a user-facing feature you made faster or more accessible. How did you measure the result?",
            "cue": "Name the user need, the implementation choice, and the evidence that it worked.",
            "rubric": (86, 78, 91),
        },
        "Product": {
            "question": "Tell me about a product decision you made with incomplete data. What did you learn?",
            "cue": "Frame the customer problem, the signal you used, and the outcome you observed.",
            "rubric": (79, 84, 87),
        },
        "System Design": {
            "question": "How would you design a notification service that can scale across regions?",
            "cue": "Clarify requirements, outline the core components, and call out reliability trade-offs.",
            "rubric": (84, 76, 82),
        },
    }

    hero_left, hero_right = st.columns([1.02, 0.98], gap="large")
    with hero_left:
        st.markdown(
            '<div class="home-eyebrow"><span class="home-eyebrow-dot"></span>'
            'AI-POWERED INTERVIEW PRACTICE</div>'
            '<h1 class="home-hero-title">Make the next interview feel familiar.</h1>'
            '<p class="home-hero-copy">Practice with role-specific questions, work through '
            'a realistic interview, and get clear feedback on what to strengthen before '
            'the real conversation.</p>',
            unsafe_allow_html=True,
        )
        if st.session_state.user:
            if st.button(
                "Go to dashboard",
                key="hero_dashboard",
                type="primary",
            ):
                st.session_state.step = "home"
                st.rerun()
        else:
            hero_auth_event = auth_widget(
                authenticated=False,
                variant="primary",
                key="firebase_google_auth_hero",
                observe=False,
            )
            handle_auth_event(hero_auth_event)
        st.markdown(
            '<a class="hero-secondary-link" href="#sample-feedback">See sample feedback&nbsp; →</a>'
            '<div class="home-trust-row">'
            '<span>8 focused questions</span><span class="home-trust-separator">·</span>'
            '<span>~10 min</span><span class="home-trust-separator">·</span>'
            '<span>Session-based practice</span></div>',
            unsafe_allow_html=True,
        )
    with hero_right:
        st.markdown('<div class="hero-visual-backdrop"></div>', unsafe_allow_html=True)
        with st.container(border=True):
            selected_role = st.radio(
                "Preview interview role",
                role_options,
                horizontal=True,
                label_visibility="collapsed",
                key="sample_role",
            )
            preview = role_preview[selected_role]
            rubric_markup = "".join(
                f'<div class="rubric-item"><div class="rubric-label">'
                f'<span>{label}</span><span class="rubric-value">{score}</span></div>'
                f'<div class="rubric-track"><div class="rubric-fill" style="width:{score}%"></div></div></div>'
                for label, score in zip(
                    ("Clarity", "Evidence", "Relevance"),
                    preview["rubric"],
                )
            )
            st.markdown(
                f"""
                <div class="session-preview-title">A focused practice session</div>
                <div class="session-preview-content">
                  <div class="session-preview-bar">
                    <span class="session-preview-label">{html.escape(selected_role)}</span>
                    <span class="session-live"><span class="session-live-dot"></span>LIVE PREVIEW&nbsp; · &nbsp;<span class="tabular">00:42</span></span>
                  </div>
                  <div class="session-progress">
                    <div class="session-progress-track"><div class="session-progress-fill"></div></div>
                    <span class="session-progress-count">03 / 08</span>
                  </div>
                  <div class="session-preview-label">ROLE-SPECIFIC QUESTION</div>
                  <p class="session-question">“{html.escape(preview["question"])}”</p>
                  <div class="session-cue">
                    <span class="session-cue-icon" aria-hidden="true">
                      <svg viewBox="0 0 20 20" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"><path d="M10 2.5 11.5 8.5 17.5 10 11.5 11.5 10 17.5 8.5 11.5 2.5 10 8.5 8.5 10 2.5Z"/></svg>
                    </span>
                    <span>{html.escape(preview["cue"])}</span>
                  </div>
                  <div class="session-rubric" aria-label="Sample feedback rubric">
                    {rubric_markup}
                  </div>
                  <div class="session-preview-note">Interactive sample only · rubric values are illustrative, not a generated interview score.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown(
        """
        <div class="role-strip" id="roles">
          <span class="role-strip-label">Practice across formats</span>
          <span class="role-chip">Behavioral</span>
          <span class="role-chip">System design</span>
          <span class="role-chip">Coding walkthroughs</span>
          <span class="role-chip">Staff &amp; PM loops</span>
          <span class="role-chip">Video &amp; text</span>
        </div>
        <section class="home-section" aria-labelledby="features-title">
          <p class="home-section-kicker">Built for deliberate practice</p>
          <h2 class="home-section-title" id="features-title">What makes practice actually stick</h2>
          <p class="home-section-copy">A clear structure for rehearsing the work you want to do next—not another generic list of interview tips.</p>
          <div class="home-bento">
            <article class="bento-card">
              <div class="bento-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v16H6.5A2.5 2.5 0 0 0 4 21z"/><path d="M4 5.5v13A2.5 2.5 0 0 1 6.5 16H20M8 7h8M8 10h6"/></svg>
              </div>
              <h3>Role and resume context</h3>
              <p>Set a target role and add a PDF resume so questions can reflect the experience you want to discuss.</p>
              <div class="mini-tags"><span class="mini-tag">Backend Engineer</span><span class="mini-tag">Resume context added</span><span class="mini-tag">Role-specific prompts</span></div>
            </article>
            <article class="bento-card">
              <div class="bento-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>
              </div>
              <h3>Realistic pacing</h3>
              <p>Work through eight focused questions one at a time, in video or text, with space to organize your answer.</p>
              <div class="mini-progress-list"><div class="mini-progress-row">Question 03 <div class="mini-progress-track"><div class="mini-progress-fill" style="width:38%"></div></div></div><div class="mini-progress-row">About 10 minutes</div></div>
            </article>
            <article class="bento-card">
              <div class="bento-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19V5m0 14h16"/><path d="m7 15 4-4 3 2 5-6"/></svg>
              </div>
              <h3>Actionable feedback</h3>
              <p>After you finish, review per-answer scores and notes, resume fit, missing skills, and a suggested project.</p>
              <div class="mini-score-row"><span class="mini-score">Question notes<strong>Per answer</strong></span><span class="mini-score">Role fit<strong>Estimate</strong></span><span class="mini-score">Next step<strong>Project idea</strong></span></div>
            </article>
            <article class="bento-card">
              <div class="bento-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="3" width="16" height="18" rx="3"/><path d="M8 7h8M8 11h8M8 15h4"/></svg>
              </div>
              <h3>Session-based by design</h3>
              <p>Firebase handles Google sign-in. Interview setup and answers are used during the active practice session, not shown as a shared profile.</p>
              <div class="privacy-note"><span class="session-cue-icon" aria-hidden="true">↗</span><span>Resume text is sent to the configured AI service to prepare questions. See the privacy FAQ for details.</span></div>
            </article>
          </div>
        </section>
        <section class="home-section" id="how-it-works" aria-labelledby="workflow-title">
          <p class="home-section-kicker">A practical workflow</p>
          <h2 class="home-section-title" id="workflow-title">From setup to useful next steps</h2>
          <div class="workflow-grid">
            <article class="workflow-step"><span class="workflow-number">01</span><h3>Set your context</h3><p>Choose the role you’re preparing for and upload a PDF resume to shape the questions.</p></article>
            <article class="workflow-step"><span class="workflow-number">02</span><h3>Practice realistically</h3><p>Answer a focused sequence in video or text, one question at a time.</p></article>
            <article class="workflow-step"><span class="workflow-number">03</span><h3>Review your answers</h3><p>Finish the session to see question-by-question feedback and areas to strengthen.</p></article>
          </div>
        </section>
        <section class="home-section" id="feedback" aria-labelledby="feedback-section-title">
          <div id="sample-feedback"></div>
          <p class="home-section-kicker">See the payoff</p>
          <h2 class="home-section-title" id="feedback-section-title">Feedback you can act on before the real conversation</h2>
          <p class="home-section-copy">The report reviews answers after you finish. Here’s an illustrative example of the kind of signal it is designed to surface.</p>
        </section>
        """,
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        feedback_left, feedback_right = st.columns([0.85, 1.15], gap="large")
        with feedback_left:
            st.markdown(
                '<div class="sample-feedback-title">'
                '<span class="feedback-label">Illustrative sample</span>'
                '<div class="feedback-score">8<small>/ 10 · answer score</small></div>'
                '<p style="margin:0;color:#64748b;font-size:12px;line-height:1.6">'
                'A strong foundation with room to make the impact more concrete.</p>'
                '</div>',
                unsafe_allow_html=True,
            )
        with feedback_right:
            st.markdown(
                '<div class="feedback-row"><span class="feedback-check">✓</span><div>'
                '<strong>Strong signal</strong>You explained the reliability issue and the decision you made clearly.</div></div>'
                '<div class="feedback-row"><span class="feedback-check">＋</span><div>'
                '<strong>Missing metric</strong>Add a measurable result—such as reduced errors or improved uptime—if you have one.</div></div>'
                '<div class="feedback-row"><span class="feedback-check">↗</span><div>'
                '<strong>Tighter framing</strong>Lead with the system impact, then briefly explain your approach and trade-off.</div></div>',
                unsafe_allow_html=True,
            )
    st.markdown(
        '<p style="margin:10px 0 0;color:#94a3b8;font-size:10px">'
        'Example content only. Scores and feedback are generated from each completed practice session.</p>'
        '<div id="privacy"></div>'
        '<section class="home-section" id="faq" aria-labelledby="faq-title">'
        '<p class="home-section-kicker">A few details</p>'
        '<h2 class="home-section-title" id="faq-title">Frequently asked questions</h2>'
        '</section>',
        unsafe_allow_html=True,
    )
    with st.expander("What happens to my resume and interview answers?"):
        st.write(
            "Google sign-in is handled by Firebase. Resume text is sent to the "
            "configured AI service to prepare questions, and completed answers "
            "are sent for feedback. Interview data is held in the active app "
            "session; this app does not provide a saved interview-history page."
        )
    with st.expander("Why do I need to sign in with Google?"):
        st.write(
            "Google sign-in authenticates your account through Firebase before "
            "opening the interview workspace. You can explore the sample feedback "
            "and interactive preview without signing in."
        )
    with st.expander("Can I practice without video?"):
        st.write(
            "Yes. Choose Text mode to answer questions in the browser. Video mode "
            "uses the AI interviewer flow and may depend on available provider minutes."
        )
    with st.expander("How is my resume used?"):
        st.write(
            "Upload a PDF resume (up to 5 MB) during setup. Its extracted text is "
            "used with your target role to prepare interview questions and is not "
            "saved by this app."
        )
    with st.expander("What does the feedback mean?"):
        st.write(
            "After you finish, the app generates an AI practice estimate with "
            "question-by-question feedback and role-alignment notes. It is for "
            "practice only—not a hiring decision or guarantee of interview performance."
        )
    with st.container(border=True):
        final_copy_column, final_cta_column = st.columns(
            [1.65, 1],
            gap="large",
            vertical_alignment="center",
        )
        with final_copy_column:
            st.markdown(
                '<h2 class="final-cta-title">Build confidence one answer at a time.</h2>'
                '<p class="final-cta-copy">Start a focused, eight-question practice session. Most sessions take about 10 minutes.</p>',
                unsafe_allow_html=True,
            )
        with final_cta_column:
            if st.session_state.user:
                if st.button(
                    "Go to dashboard",
                    key="footer_dashboard",
                    type="primary",
                ):
                    st.session_state.step = "home"
                    st.rerun()
            else:
                final_auth_event = auth_widget(
                    authenticated=False,
                    variant="primary",
                    key="firebase_google_auth_footer",
                    observe=False,
                )
                handle_auth_event(final_auth_event)
    st.markdown(
        """
        <footer class="footer-grid">
          <div><div class="footer-brand">Interview Studio</div>
            <p class="footer-summary">Structured interview practice for the questions that matter to your next role.</p></div>
          <div><p class="footer-heading">Product</p><div class="footer-links">
            <a href="#roles">Practice formats</a><a href="#how-it-works">How it works</a><a href="#feedback">Sample feedback</a></div></div>
          <div><p class="footer-heading">Explore</p><div class="footer-links">
            <a href="#roles">Role tracks</a><a href="#faq">Frequently asked questions</a><a href="#sample-feedback">Try the sample</a></div></div>
          <div><p class="footer-heading">Privacy &amp; terms</p><div class="footer-links">
            <a href="#privacy">Privacy details</a><a href="#faq">Session &amp; data FAQ</a></div></div>
        </footer>
        <div class="footer-bottom"><span>© 2026 Interview Studio</span><span>Firebase sign-in · Session-based practice · AI-generated feedback</span></div>
        """,
        unsafe_allow_html=True,
    )


# Check avatar minutes once for this browser session.
def check_minutes():
    if st.session_state.minutes_checked:
        return
    st.session_state.minutes_checked = True
    st.session_state.minutes_left = get_minutes_left()


# Show the avatar minute status in one consistent place.
def show_minutes():
    minutes = st.session_state.minutes_left
    if minutes is None:
        st.caption("Free avatar minutes left this month: unknown")
        return
    st.caption(
        f"Free avatar minutes left this month: {int(minutes)}"
    )
    if int(minutes) < 10:
        st.warning(
            "At least 10 free avatar minutes are needed for video. "
            "You can still practise in Text mode."
        )


# Render chat history and a chat input bubble.
def show_chat():
    for item in st.session_state.chat:
        st.chat_message(item["who"]).write(item["text"])


# Display the name screen and process the first chat answer.
def show_name_screen():
    show_header()
    check_minutes()
    show_minutes()
    st.markdown(
        '<section class="prompt-card"><div class="prompt-mark">IS</div><div>'
        '<h2 style="margin:0 0 6px;font-size:20px">Let’s set up your interview</h2>'
        '<p style="margin:0">What should your AI interviewer call you?</p>'
        '</div></section>',
        unsafe_allow_html=True,
    )
    name = st.text_input(
        "Your name",
        placeholder="Enter your name",
        max_chars=40,
        key="candidate_name_input",
    )
    if st.button(
        "Continue  →",
        type="primary",
        disabled=not name.strip(),
    ):
        st.session_state.name = name.strip()
        st.session_state.step = "role"
        st.rerun()


# Display the role screen and validate the second chat answer.
def show_role_screen():
    show_header()
    show_minutes()
    display_name = html.escape(st.session_state.name or "there")
    st.markdown(
        f"""
        <section class="prompt-card">
          <div class="prompt-mark">01</div>
          <div>
            <h2 style="margin:0 0 6px;font-size:20px">Which role are you preparing for, {display_name}?</h2>
            <p style="margin:0">For example: AI Engineer, Software Developer, or Product Manager.</p>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    st.caption("Suggested")
    suggestions = ["AI Engineer", "Software Developer", "Backend Engineer"]
    suggestion_columns = st.columns(len(suggestions))
    for column, suggestion in zip(suggestion_columns, suggestions):
        if column.button(suggestion, key=f"role_suggestion_{suggestion}"):
            st.session_state.role_input = suggestion
            st.rerun()
    role_column, continue_column = st.columns([5, 1])
    role = role_column.text_input(
        "Target role",
        placeholder="Type the role, for example AI Engineer",
        key="role_input",
        label_visibility="collapsed",
    )
    if continue_column.button(
        "Continue  →",
        type="primary",
        use_container_width=True,
        disabled=not role.strip(),
    ):
        st.session_state.role = role.strip()[:60]
        st.session_state.step = "resume"
        st.rerun()


# Write questions after the resume was successfully read.
def prepare_questions():
    try:
        st.session_state.questions = make_questions(
            st.session_state.role,
            st.session_state.resume_text,
        )
    except Exception as error:
        message = str(error)
        if "GROQ_API_KEY" in message:
            st.error(
                "A required API key is missing. Open your .env file, "
                "add GROQ_API_KEY, and restart the app."
            )
        else:
            st.error(
                "The AI could not write your questions right now. "
                "Please wait a moment and click Try again."
            )
            if st.button("Try again", key="question_try_again"):
                with st.spinner("Writing your interview questions..."):
                    prepare_questions()
        return False
    st.session_state.chat.append(
        {"who": "assistant", "text": (
            f"Your {len(st.session_state.questions)} interview questions "
            f"are ready, {st.session_state.name}."
        )}
    )
    st.session_state.step = "choose"
    st.rerun()
    return True


# Display resume upload and make questions with friendly errors.
def show_resume_screen():
    show_header()
    st.markdown(
        '<section class="prompt-card"><div class="prompt-mark">IS</div><div>'
        '<h2 style="margin:0 0 6px;font-size:20px">Add your resume</h2>'
        '<p style="margin:0">We’ll use your experience to make the questions more relevant to your target role.</p>'
        '</div></section>',
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    uploaded = st.file_uploader(
        "Upload your resume (PDF only, up to 5 MB)",
        type=["pdf"],
    )
    continue_button = st.button(
        "Continue",
        type="primary",
        disabled=uploaded is None,
    )
    if continue_button:
        try:
            with st.spinner("Reading your resume..."):
                st.session_state.resume_text = read_resume(uploaded)
        except Exception as error:
            st.error(str(error))
            return
        with st.spinner("Writing your interview questions..."):
            prepare_questions()
    st.caption(
        "Your resume text is sent to an AI service to write your questions. "
        "This app does not store it anywhere."
    )


# Offer text or video interview and create the avatar only on request.
def show_choose_screen():
    show_header()
    st.markdown(
        f'<p class="eyebrow">SESSION READY &nbsp; · &nbsp; '
        f'{html.escape(st.session_state.role)} &nbsp; · &nbsp; '
        f'{len(st.session_state.questions)} questions</p>',
        unsafe_allow_html=True,
    )
    st.markdown(
        "<h1 style='font-size:30px;margin:6px 0'>How would you like to take the interview?</h1>"
        "<p>Both formats use the same role-specific questions and produce a full scored report.</p>",
        unsafe_allow_html=True,
    )
    minutes = st.session_state.minutes_left
    video_disabled = (
        isinstance(minutes, int) and minutes < 10
    )
    video_column, text_column = st.columns(2, gap="large")
    with video_column:
        with st.container(border=True):
            st.markdown(
                '<p class="eyebrow">SPOKEN SESSION</p>'
                '<h2 style="font-size:22px">Video interview</h2>',
                unsafe_allow_html=True,
            )
            st.write(
                "A spoken interview with your AI interviewer for realistic pacing and delivery practice."
            )
            st.markdown(
                '<div class="section-rule">8 questions · about 10 minutes. '
                'Allow your microphone when the browser asks.</div>',
                unsafe_allow_html=True,
            )
            video_button = st.button(
                "Start video interview  →",
                type=(
                    "primary"
                    if st.session_state.mode == "video"
                    else "secondary"
                ),
                use_container_width=True,
                disabled=video_disabled,
            )
            if video_disabled:
                st.warning(
                    "At least 10 free avatar minutes are needed for video. "
                    "You can still practise in Text mode."
                )
    with text_column:
        with st.container(border=True):
            st.markdown(
                '<p class="eyebrow">SELF-PACED SESSION</p>'
                '<h2 style="font-size:22px">Text interview</h2>',
                unsafe_allow_html=True,
            )
            st.write(
                "The same role-specific questions, answered in writing at your own pace."
            )
            st.markdown(
                f'<div class="section-rule">Same {len(st.session_state.questions)} '
                'questions, presented one at a time with no microphone needed.</div>',
                unsafe_allow_html=True,
            )
            text_button = st.button(
                "Use text mode",
                type=(
                    "primary"
                    if st.session_state.mode == "text"
                    else "secondary"
                ),
                use_container_width=True,
            )
    if text_button:
        st.session_state.mode = "text"
        st.session_state.answers = [
            "" for _ in st.session_state.questions
        ]
        st.session_state.text_question_index = 0
        st.session_state.step = "text"
        st.rerun()
    if video_button:
        try:
            with st.spinner("Getting your video interviewer ready..."):
                agent_id = create_interviewer(
                    st.session_state.name,
                    st.session_state.role,
                    st.session_state.questions,
                )
            st.session_state.agent_id = agent_id
            st.session_state.mode = "video"
            st.session_state.step = "video"
            st.rerun()
        except Exception as error:
            st.error(str(error))


# Embed the selected Beyond Presence interviewer in this page.
def show_video_screen():
    show_header()
    st.markdown(
        f"<p class='eyebrow'>LIVE PRACTICE SESSION</p>"
        f"<h1 style='font-size:34px;margin-bottom:8px'>"
        f"{html.escape(st.session_state.role)}</h1>",
        unsafe_allow_html=True,
    )
    st.write(
        "Allow your microphone when your browser asks. The interviewer "
        f"will ask {len(st.session_state.questions)} questions one at a time. "
        "Allow 1–2 minutes per answer, and finish early whenever you are done."
    )
    frame = (
        '<iframe src="https://bey.chat/'
        + st.session_state.agent_id
        + '" allow="camera; microphone; fullscreen" allowfullscreen '
        'style="width:100%; height:600px; border:none; border-radius:8px; background:#111827;"></iframe>'
    )
    with st.container(border=True):
        components.html(frame, height=620)
        st.caption(
            "You are speaking with an AI interviewer, not a real human. "
            "Your answers will be scored when you finish."
        )
    st.link_button(
        "Video not showing? Open it in a new tab",
        f"https://bey.chat/{st.session_state.agent_id}",
    )
    show_finish_interview_control()


# Save one text answer and advance to the next interview question.
def advance_text_interview(answer, skip=False):
    index = st.session_state.text_question_index
    st.session_state.answers[index] = "" if skip else answer.strip()
    if index + 1 == len(st.session_state.questions):
        st.session_state.step = "wrapup"
    else:
        st.session_state.text_question_index += 1
    st.rerun()


# Ask text questions one at a time in a realistic interview sequence.
def show_text_screen():
    show_header()
    st.markdown(
        f"<h1 style='font-size:30px;margin-bottom:4px'>Text interview for "
        f"{html.escape(st.session_state.role)}</h1>",
        unsafe_allow_html=True,
    )
    questions = st.session_state.questions
    index = st.session_state.text_question_index
    total = len(questions)
    if index >= total:
        st.session_state.step = "scoring"
        st.rerun()
    if index == 0:
        phase = "Introduction"
    elif index < 5:
        phase = "Technical & resume deep dive"
    else:
        phase = "HR & role fit"
    st.progress((index + 1) / total)
    st.caption(f"{phase} · Question {index + 1} of {total}")
    with st.container(border=True):
        st.markdown(f"### {questions[index]}")
        st.caption("Plan for a thoughtful answer of about 1–2 minutes.")
        answer = st.text_area(
            "Your answer",
            height=190,
            placeholder="Explain your approach and include a specific example where possible.",
            key=f"text_answer_{index}",
        )
        answer_column, skip_column = st.columns([3, 1])
        if answer_column.button(
            "Save answer & continue  →",
            type="primary",
            use_container_width=True,
            disabled=not answer.strip(),
        ):
            advance_text_interview(answer)
        if skip_column.button("Skip", use_container_width=True):
            advance_text_interview("", skip=True)


# Let candidates finish whenever they are done and score collected answers.
def show_finish_interview_control():
    st.caption(
        "Your answers will be evaluated when you finish. Unanswered questions "
        "will be marked accordingly."
    )
    if st.button(
        "Finish interview",
        type="primary",
        use_container_width=True,
    ):
        st.session_state.step = "scoring"
        st.rerun()


# Let the candidate close the text interview after answering each question.
def show_text_wrapup_screen():
    show_header()
    st.subheader("That’s a wrap")
    st.write(
        "Thanks for practising. Your introduction, technical and resume "
        "deep dive, and HR questions are complete."
    )
    st.text_area(
        "What question would you ask the interviewer?",
        placeholder="For example: What would success look like in the first 90 days?",
        key="candidate_closing_question",
        height=100,
    )
    show_finish_interview_control()


# Get the video transcript and handle the two transcript error cases.
def collect_video_transcript():
    try:
        conversation = get_conversation_text(st.session_state.agent_id)
        if not conversation.strip():
            st.error(
                "I didn't hear any answers in the interview. "
                "You can try the video interview again or use Text mode."
            )
            st.session_state["_last_transcript_error"] = "E13"
            show_transcript_buttons()
            return False
        st.session_state.conversation_text = conversation
        return True
    except Exception as error:
        message = str(error)
        st.error(message)
        if "I didn't hear any answers" in message:
            st.session_state["_last_transcript_error"] = "E13"
        else:
            st.session_state["_last_transcript_error"] = "E12"
        show_transcript_buttons()
        return False


# Offer retry and text fallback after a transcript problem.
def show_transcript_buttons():
    columns = st.columns(2)
    if st.session_state.get("_last_transcript_error") == "E13":
        if columns[0].button("Try the video interview again"):
            st.session_state.step = "choose"
            st.rerun()
        if columns[1].button("Use text mode"):
            st.session_state.mode = "text"
            st.session_state.answers = [
                "" for _ in st.session_state.questions
            ]
            st.session_state.text_question_index = 0
            st.session_state.step = "text"
            st.rerun()
        return
    if columns[0].button("Try again"):
        st.rerun()
    if columns[1].button("Use text mode"):
        st.session_state.mode = "text"
        st.session_state.answers = [
            "" for _ in st.session_state.questions
        ]
        st.session_state.text_question_index = 0
        st.session_state.step = "text"
        st.rerun()


# Score text or video answers and return to the scorecard.
def show_scoring_screen():
    show_header()
    st.success(
        "Interview complete. Thanks for taking the time to practise."
    )
    if st.session_state.mode == "video":
        with st.spinner("Collecting what was said in your interview..."):
            if not collect_video_transcript():
                return
    try:
        with st.spinner("Scoring your answers..."):
            conversation = st.session_state.conversation_text
            if st.session_state.mode == "text":
                conversation = "\n".join(
                    f"Question {index}: {question} Answer {index}: {answer}"
                    for index, (question, answer) in enumerate(
                        zip(
                            st.session_state.questions,
                            st.session_state.answers,
                        ),
                        1,
                    )
                )
            st.session_state.result = score_interview(
                st.session_state.role,
                st.session_state.resume_text,
                st.session_state.questions,
                conversation,
            )
        st.session_state.step = "scorecard"
        st.rerun()
    except Exception as error:
        st.error(str(error))
        if st.button("Try again", type="primary"):
            st.rerun()


# Render the final interview and resume scorecard.
def show_scorecard_screen():
    show_header()
    st.markdown(
        '<p class="eyebrow">PRACTICE REPORT</p>'
        '<h1 style="font-size:34px;margin-bottom:8px">Interview feedback</h1>',
        unsafe_allow_html=True,
    )
    st.caption(
        f"{st.session_state.name} · {st.session_state.role}"
    )
    result = st.session_state.result
    score_column, fit_column = st.columns(2)
    score_column.metric(
        "Overall interview score",
        f"{result['interview_score']} / 100",
    )
    fit_column.metric(
        "Role alignment",
        f"{result['resume_fit_percent']}%",
    )
    st.markdown("## Question-by-question feedback")
    for index, answer in enumerate(result["answers"], 1):
        with st.expander(
            f"Q{index}: {answer['question']}  ·  {answer['score']}/10"
        ):
            st.write("What you said:")
            st.write(answer["summary"])
            st.write("What was missing:")
            if answer["missing"]:
                for point in answer["missing"]:
                    st.write(f"- {point}")
            else:
                st.write("Nothing important was missing.")
    st.markdown("## Skills to consider highlighting")
    for skill in result["missing_skills"]:
        st.write(f"- {skill}")
    st.markdown("## Suggested portfolio project")
    st.info(result["project_idea"])
    st.caption(
        "This is an AI-generated practice estimate, not a hiring decision."
    )
    if st.button(
        "Start a new interview",
        type="primary",
        use_container_width=True,
    ):
        start_over()


init_state()

if not st.session_state.user:
    show_home_screen()
elif st.session_state.step in {"home", "landing"}:
    show_home_screen()
elif st.session_state.step == "name":
    show_name_screen()
elif st.session_state.step == "role":
    show_role_screen()
elif st.session_state.step == "resume":
    show_resume_screen()
elif st.session_state.step == "choose":
    show_choose_screen()
elif st.session_state.step == "video":
    show_video_screen()
elif st.session_state.step == "text":
    show_text_screen()
elif st.session_state.step == "wrapup":
    show_text_wrapup_screen()
elif st.session_state.step == "scoring":
    show_scoring_screen()
elif st.session_state.step == "scorecard":
    show_scorecard_screen()
