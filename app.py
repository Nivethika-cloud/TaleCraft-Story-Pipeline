import html
import math
import time
from concurrent.futures import ThreadPoolExecutor
from backend.database import engine, Base
from sqlalchemy import text
from backend import models
Base.metadata.create_all(bind=engine)


def migrate_story_history_schema():
    with engine.begin() as connection:
        columns = {
            row[1]
            for row in connection.exec_driver_sql("PRAGMA table_info(stories)").fetchall()
        }
        if "user_id" not in columns:
            connection.exec_driver_sql(
                "ALTER TABLE stories ADD COLUMN user_id INTEGER REFERENCES users(id)"
            )
        if "created_at" not in columns:
            connection.exec_driver_sql(
                "ALTER TABLE stories ADD COLUMN created_at DATETIME"
            )


migrate_story_history_schema()
import streamlit as st

from backend.workflow.story_workflow import generate_story_workflow
from backend.database import SessionLocal
from backend.models import Story, User
from backend.auth import hash_password, verify_password
import re



st.set_page_config(

    page_title="TaleCraft",
    page_icon="📖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

if "page" not in st.session_state:
    st.session_state.page = "home"

if "story" not in st.session_state:
    st.session_state.story = ""

if "preferences" not in st.session_state:
    st.session_state.preferences = {}

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "current_user" not in st.session_state:
    st.session_state.current_user = None

if "auth_page" not in st.session_state:
    st.session_state.auth_page = "login"



st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&family=Lato:wght@400;700;900&display=swap');


/* SKY BACKGROUND: lavender, peach and cloud layers with soft stars */

.stApp {
    isolation: isolate;
    background:
        linear-gradient(180deg, #b9bfe6 0%, #d8cfe9 26%, #f1d9e2 56%, #fbe8e0 80%, #fdf4ee 100%);
    background-attachment: fixed;
    color: #49333d;
    font-family: 'Plus Jakarta Sans', sans-serif;
}

[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stHeader"] {
    background: transparent !important;
}

.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    z-index: -1;
    pointer-events: none;
    background:
        radial-gradient(1.4px 1.4px at 8% 14%, #ffffff 60%, transparent 100%),
        radial-gradient(1.2px 1.2px at 22% 42%, #fff7e0 60%, transparent 100%),
        radial-gradient(1.6px 1.6px at 37% 9%, #ffffff 60%, transparent 100%),
        radial-gradient(1.2px 1.2px at 58% 22%, #ffffff 60%, transparent 100%),
        radial-gradient(1.5px 1.5px at 73% 48%, #fff7e0 60%, transparent 100%),
        radial-gradient(1.3px 1.3px at 91% 18%, #ffffff 60%, transparent 100%),
        radial-gradient(1.4px 1.4px at 12% 74%, #fff7e0 60%, transparent 100%),
        radial-gradient(1.2px 1.2px at 47% 66%, #ffffff 60%, transparent 100%),
        radial-gradient(1.5px 1.5px at 84% 78%, #fff7e0 60%, transparent 100%),
        radial-gradient(ellipse 28% 14% at 14% 84%, rgba(255,255,255,0.9) 0%, transparent 70%),
        radial-gradient(ellipse 30% 16% at 86% 88%, rgba(255,255,255,0.85) 0%, transparent 70%),
        radial-gradient(ellipse 22% 12% at 6% 40%, rgba(255,255,255,0.7) 0%, transparent 70%),
        radial-gradient(ellipse 24% 13% at 92% 42%, rgba(255,255,255,0.7) 0%, transparent 70%),
        radial-gradient(ellipse 20% 10% at 40% 20%, rgba(255,255,255,0.5) 0%, transparent 70%),
        radial-gradient(ellipse 22% 11% at 70% 25%, rgba(255,255,255,0.55) 0%, transparent 70%);
}

footer {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1450px;
    padding: 1rem 3rem 2rem;
}


/* PROFILE */

.profile-bar {
    display: flex;
    justify-content: center;
    align-items: center;
    margin-bottom: 0;
    height: 50px;
}

.profile {
    background: rgba(255,251,247,0.98);
    border: 1.5px solid #d9b8c7;
    border-radius: 11px;
    padding: 0 12px;
    color: #572b3c;
    font-weight: 800;
    font-size: 16px;
    min-height: 50px;
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
}


/* TALECRAFT HEADER */

.hero {
    text-align: center;
    padding: 15px 0 35px;
}

.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: clamp(42px, 5vw, 62px);
    font-weight: 700;
    color: #634052;
    margin-bottom: 8px;
}

.hero-subtitle {
    font-size: 17px;
    color: #79616c;
    font-style: italic;
}

.hero-divider {
    width: 170px;
    height: 2px;
    background: #b78c9c;
    margin: 18px auto 0;
}


/* FORM CONTAINER */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,252,249,0.92);
    border: 1px solid #e5d2d0 !important;
    border-radius: 20px !important;
    box-shadow: 0 8px 25px rgba(85,58,64,0.07);
    padding: 24px 25px;
}


/* FORM HEADING */

.form-heading {
    text-align: center;
    font-family: 'Playfair Display', serif;
    font-size: 42px;
    line-height: 1.2;
    font-weight: 700;
    color: #634052;
    margin: 0 0 8px 0;
}

.form-description {
    text-align: center;
    color: #79666d;
    font-size: 17px;
    font-weight: 500;
    line-height: 1.6;
    margin: 0 0 30px 0;
}


/* WIDGET LABELS */

div[data-testid="stWidgetLabel"] p,
div[data-testid="stWidgetLabel"] label,
div[data-testid="stWidgetLabel"] span,
.stSelectbox label,
.stTextInput label,
.stTextArea label,
.stCheckbox label,
.stSelectbox label p,
.stTextInput label p,
.stTextArea label p {

    color: #572b3c !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 18px !important;
    font-weight: 800 !important;
    line-height: 1.45 !important;
}

/* STORY IDEA LABEL */

div[data-testid="stTextArea"] div[data-testid="stWidgetLabel"] p {
    font-size: 20px !important;
    font-weight: 800 !important;
}


/* DROPDOWNS */

div[data-baseweb="select"] > div {
    background-color: #292824 !important;
    border: 1.4px solid #292824 !important;
    border-radius: 10px !important;
    min-height: 48px !important;
}

div[data-baseweb="select"] div,
div[data-baseweb="select"] span {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 17px !important;
    font-weight: 600 !important;
}

div[data-baseweb="select"] input {
    font-size: 17px !important;
}


/* TEXT INPUTS */

.stTextInput input,
.stTextArea textarea {
    background-color: #fffdfb !important;
    color: #49333d !important;
    border: 1.5px solid #3e3837 !important;
    border-radius: 10px !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 17px !important;
    font-weight: 500 !important;
}

.stTextArea textarea {
    min-height: 112px !important;
    line-height: 1.65 !important;
    padding: 14px 16px !important;
}

.stTextInput input {
    min-height: 48px !important;
    padding: 10px 15px !important;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #99858c !important;
    font-size: 16px !important;
    font-weight: 400 !important;
}

.stTextInput input:disabled {
    background-color: #e9e2df !important;
    color: #a99b9e !important;
    -webkit-text-fill-color: #a99b9e !important;
    border-color: #d9ccca !important;
    cursor: not-allowed !important;
    opacity: 0.8;
}


/* CENTERED STORY THEME */

.theme-heading-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 16px;
    width: 100%;
    margin: 22px 0 12px 0;
}

.theme-heading-line {
    flex: 1;
    height: 1.5px;
    background: #b78c9c;
    opacity: 0.9;
}

.theme-heading-pill {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    padding: 10px 25px;
    border: 1.5px solid #d9bfc7;
    border-radius: 13px;
    background: rgba(244, 226, 228, 0.72);
    color: #572b3c;
    font-family: 'Lato', 'Source Sans 3', sans-serif !important;
    font-size: 20px;
    font-weight: 900;
    line-height: 1.35;
    letter-spacing: 0;
    word-spacing: normal;
    white-space: nowrap;
}


/* CHECKBOX */

div[data-testid="stCheckbox"] label,
div[data-testid="stCheckbox"] label p,
div[data-testid="stCheckbox"] span {
    color: #49333d !important;
    font-size: 16px !important;
    font-weight: 600 !important;
}


/* BUTTON */

.stButton button {
    background: #aa7b8e !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 11px !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 18px !important;
    font-weight: 800 !important;
    letter-spacing: 0.1px;
    padding: 14px 25px !important;
    min-height: 54px !important;
    transition: all 0.2s ease;
}

.stButton button:hover {
    background: #93677b !important;
    transform: translateY(-1px);
}

.stFormSubmitButton button,
.stDownloadButton button {
    background: #aa7b8e !important;
    color: #ffffff !important;
    border: 1px solid #aa7b8e !important;
    border-radius: 11px !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 17px !important;
    font-weight: 800 !important;
    min-height: 52px !important;
    padding: 13px 22px !important;
}
.stFormSubmitButton button:hover,
.stDownloadButton button:hover {
    background: #93677b !important;
    border-color: #93677b !important;
    color: #ffffff !important;
}
.stFormSubmitButton button p,
.stDownloadButton button p {
    color: #ffffff !important;
    font-weight: 800 !important;
}


/* STORY OUTPUT */

.story-output {
    font-family: 'Lato', sans-serif;
    background: #fffdf9;
    border: 1px solid #e7d8d4;
    border-left: 5px solid #b48a9b;
    border-radius: 14px;
    padding: 32px;
    color: #49333d;
    line-height: 2;
    font-size: 23px;
    font-weight: 500;
    color: #382632;
    line-height: 2.05;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

.story-title {
    font-family: 'Playfair Display', serif;
    font-size: clamp(34px, 3.5vw, 44px);
    font-weight: 700;
    line-height: 1.3;
    color: #634052;
    text-align: center;
    margin: 8px auto 28px;
    max-width: 950px;
}


/* LOADING SCREEN */

.loading-overlay {
    position: fixed;
    inset: 0;
    z-index: 999999;
    display: grid;
    place-items: center;
    padding: 24px;
    background: rgba(249, 241, 237, 0.78);
    -webkit-backdrop-filter: blur(14px);
    backdrop-filter: blur(14px);
}

.loading-container {
    box-sizing: border-box;
    width: min(680px, 94vw);
    max-width: 680px;
    margin: 0;
    padding: 48px 34px;
    text-align: center;
    background: rgba(255, 252, 249, 0.97);
    border: 1.5px solid #dfc5d0;
    border-radius: 24px;
    box-shadow: 0 18px 55px rgba(85, 58, 64, 0.18);
}

.progress-ring {
    width: 142px;
    height: 142px;
    margin: 0 auto 28px;
    border-radius: 50%;
    display: grid;
    place-items: center;
    position: relative;
    animation: ringFloat 2.8s ease-in-out infinite;
}

.progress-ring::before {
    content: "";
    position: absolute;
    inset: 0;
    border-radius: 50%;

    background: conic-gradient(
        #914f70 var(--progress),
        #ead9df 0deg
    );

    -webkit-mask: radial-gradient(
        farthest-side,
        transparent calc(100% - 10px),
        #000 calc(100% - 9px)
    );

    mask: radial-gradient(
        farthest-side,
        transparent calc(100% - 10px),
        #000 calc(100% - 9px)
    );
}


.progress-value {
    position: relative;
    z-index: 1;
    font-family: 'Playfair Display', serif;
    font-size: 34px;
    font-weight: 700;
    color: #634052;
}

@keyframes ringRotate {
    from {
        transform: rotate(0deg);
    }

    to {
        transform: rotate(360deg);
    }
}

@keyframes ringFloat {
    0%, 100% {
        transform: translateY(0);
    }

    50% {
        transform: translateY(-5px);
    }
}

.loading-title {
    font-family: 'Playfair Display', serif;
    font-size: 34px;
    font-weight: 700;
    color: #634052;
    margin-bottom: 12px;
}

.loading-stage {
    color: #79666d;
    font-size: 17px;
    font-weight: 650;
    min-height: 30px;
    margin-top: 12px;
}

.loading-note {
    color: #aa7b8e;
    font-size: 14px;
    font-weight: 600;
    margin-top: 24px;
}

.loading-track {
    height: 7px;
    max-width: 430px;
    margin: 24px auto 0;
    overflow: hidden;
    border-radius: 20px;
    background: #ead9df;
}

.loading-track-fill {
    height: 100%;
    border-radius: inherit;
    background: #aa7b8e;
    transition: width 0.45s ease;
}


/* FOOTER */

.footer {
    text-align: center;
    color: #967e84;
    font-size: 13px;
    margin-top: 30px;
    padding: 15px;
}


/* RESPONSIVE DESIGN */

@media(max-width:768px) {

    .loading-container {
        padding: 34px 20px;
    }

    .loading-title {
        font-size: 28px;
    }

    .progress-ring {
        width: 124px;
        height: 124px;
    }

    .block-container {
        padding: 1rem;
    }

    .form-heading {
        font-size: 32px;
    }

    .form-description {
        font-size: 15px;
    }

    div[data-testid="stWidgetLabel"] p,
    .stSelectbox label,
    .stTextInput label,
    .stTextArea label {
        font-size: 16px !important;
    }

    .theme-heading-pill {
        font-size: 16px;
        padding: 9px 13px;
    }

    .story-output {
        padding: 20px;
        font-size: 18px;
    }

    .story-title {
        font-size: 32px;
    }

    .loading-container {
        padding: 42px 18px;
    }
}



.tale-decoration {
    position: fixed;
    z-index: 0;
    pointer-events: none;
    width: 250px;
    height: 190px;
    opacity: 0.85;
}

.tale-decoration svg,
.tale-book-decoration svg {
    width: 100%;
    height: 100%;
}

.tale-decoration-top {
    top: 0;
    left: 0;
}

.tale-decoration-bottom {
    right: 0;
    bottom: 0;
    width: 280px;
    height: 210px;
    transform: rotate(5deg);
}

.tale-book-decoration {
    position: fixed;
    z-index: 0;
    pointer-events: none;
    left: 2%;
    bottom: 1%;
    width: 125px;
    height: 85px;
    opacity: 0.8;
}

.auth-tagline {
    position: relative;
    z-index: 1;
    text-align: center;
    color: #896078;
    font-family: 'Playfair Display', serif;
    font-size: 17px;
    font-style: italic;
    letter-spacing: 0.3px;
    margin: 2vh auto 18px auto;
}

.auth-heading {
    color: #632d49;
    font-family: 'Playfair Display', serif;
    font-size: clamp(27px, 3vw, 39px);
    font-weight: 700;
    line-height: 1.2;
    text-align: center;
    margin: 5px 0 8px 0;
}

.auth-book-icon {
    color: #a76e8b;
    font-family: 'Playfair Display', serif;
    font-size: 48px;
    line-height: 1;
    text-align: center;
    margin: 0 0 8px 0;
}

.auth-caption {
    color: #856b79;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 14px;
    text-align: center;
    line-height: 1.5;
    margin: 0 0 25px 0;
}

.auth-switch-caption {
    color: #806a78;
    text-align: center;
    font-size: 13px;
    margin: 12px 0 8px 0;
}

div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) {
    position: relative;
    z-index: 1;
    background: rgba(255, 250, 249, 0.96) !important;
    border: 1.5px solid #c58da7 !important;
    border-radius: 25px !important;
    box-shadow: 0 16px 42px rgba(111, 66, 91, 0.12) !important;
    padding: 28px 30px !important;
}

div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stTextInput"] label p {
    color: #632d49 !important;
    font-size: 15px !important;
    font-weight: 700 !important;
}

div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stTextInput"] input {
    min-height: 46px !important;
    background: #fffafa !important;
    color: #543747 !important;
    border: 1.5px solid #c9a6b7 !important;
    border-radius: 10px !important;
    font-size: 15px !important;
}

div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stTextInput"] input:focus {
    border-color: #a96e8b !important;
    box-shadow: 0 0 0 2px rgba(169, 110, 139, 0.12) !important;
}

div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stFormSubmitButton"] button,
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stButton"] button {
    min-height: 62px !important;
    background: #914f70 !important;
    color: #ffffff !important;
    border: 1px solid #914f70 !important;
    border-radius: 11px !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-size: 22px !important;
    font-weight: 900 !important;
    letter-spacing: 0.15px !important;
}

div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stFormSubmitButton"] button p,
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stButton"] button p {
    color: #ffffff !important;
    font-size: 22px !important;
    font-weight: 900 !important;
}

div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stFormSubmitButton"] button:hover,
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stButton"] button:hover {
    background: #783d5b !important;
    border-color: #783d5b !important;
    color: #ffffff !important;
}

.auth-divider {
    height: 1px;
    background: #dec4d1;
    margin: 18px 0 12px 0;
}

@media (max-width: 850px) {
    .auth-tagline {
        margin-top: 1vh;
        font-size: 15px;
    }

    .tale-decoration {
        width: 150px;
        height: 120px;
    }

    .tale-decoration-bottom {
        width: 160px;
        height: 125px;
    }

    .tale-book-decoration {
        width: 85px;
        height: 60px;
    }

    div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) {
        padding: 22px 18px !important;
        border-radius: 18px !important;
    }
}



.history-heading { color:#634052; font-family:'Playfair Display',serif; font-size:46px; font-weight:700; text-align:center; margin:8px 0 6px; }
.history-subtitle { color:#806a78; text-align:center; font-size:17px; margin-bottom:26px; }
.history-card { background:transparent; border:0; padding:4px 2px 10px; margin:0; box-shadow:none; }
.history-card-title { color:#634052; font-family:'Playfair Display',serif; font-size:27px; font-weight:700; margin-bottom:10px; }
.history-card-meta { color:#594451; font-size:17px; line-height:1.9; font-weight:600; }
.history-card-preview { color:#49333d; font-size:17px; line-height:1.8; font-weight:500; margin-top:12px; padding-top:12px; border-top:1px solid #ead8e0; }
.history-count { color:#634052; font-size:18px; font-weight:800; margin:10px 0 14px; }
.history-empty { background:rgba(255,252,249,.92); border:1.5px dashed #c99eb2; border-radius:18px; padding:42px 24px; text-align:center; color:#806a78; margin-top:20px; }
.story-reading-card { background:rgba(255,252,249,.98); border:2px solid #d8b7c7; border-radius:20px; box-shadow:0 10px 28px rgba(91,55,77,.08); padding:30px 34px; margin:14px 0 24px; }
.story-reading-body { color:#382632; font-family:'Lato',sans-serif; font-size:22px; line-height:2.05; font-weight:400; white-space:pre-wrap; overflow-wrap:anywhere; }



.nav-brand {
    min-height: 54px;
    display: flex;
    align-items: center;
    gap: 12px;
    color: #4f3041;
    font-family: 'Lato', sans-serif;
    font-size: 25px;
    font-weight: 900;
    letter-spacing: 0.1px;
    padding-left: 10px;
}

.nav-brand-icon {
    color: #a87991;
    font-size: 28px;
    line-height: 1;
}

.nav-user {
    min-height: 54px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 9px;
    color: #49333d;
    font-family: 'Lato', sans-serif;
    font-size: 17px;
    font-weight: 800;
    white-space: nowrap;
}

.nav-avatar {
    width: 38px;
    height: 38px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    background: #aa7b8e;
    color: #ffffff;
    font-size: 18px;
    font-weight: 900;
}

.st-key-nav_home button,
.st-key-nav_history button,
.st-key-logout_button button {
    min-height: 54px !important;
    border-radius: 28px !important;
    background: #aa7b8e !important;
    color: #ffffff !important;
    border: 1px solid #aa7b8e !important;
    font-family: 'Lato', sans-serif !important;
    font-size: 17px !important;
    font-weight: 900 !important;
    padding: 10px 14px !important;
}

.st-key-nav_home button p,
.st-key-nav_history button p,
.st-key-logout_button button p {
    color: #ffffff !important;
    font-weight: 900 !important;
}

.st-key-nav_home button:hover,
.st-key-nav_history button:hover,
.st-key-logout_button button:hover {
    background: #874d6b !important;
    border-color: #874d6b !important;
    color: #ffffff !important;
}

.st-key-download_generated_story_button button,
.st-key-download_this_story_button button,
.st-key-back_to_my_stories_button button {
    min-height: 64px !important;
    border-radius: 13px !important;
    background: #914f70 !important;
    color: #ffffff !important;
    border: 1.5px solid #914f70 !important;
    font-family: 'Lato', sans-serif !important;
    font-size: 21px !important;
    font-weight: 900 !important;
    padding: 15px 22px !important;
}

.st-key-download_generated_story_button button p,
.st-key-download_this_story_button button p,
.st-key-back_to_my_stories_button button p {
    color: #ffffff !important;
    font-size: 21px !important;
    font-weight: 900 !important;
}

.st-key-download_generated_story_button button:hover,
.st-key-download_this_story_button button:hover,
.st-key-back_to_my_stories_button button:hover {
    background: #783d5b !important;
    border-color: #783d5b !important;
    color: #ffffff !important;
}

@media (max-width: 900px) {
    .nav-brand {
        font-size: 20px;
    }
    .nav-user {
        font-size: 14px;
    }
    .st-key-nav_home button,
    .st-key-nav_history button,
    .st-key-logout_button button {
        font-size: 14px !important;
        padding: 8px 6px !important;
    }
}

/* AUTH FORM READABILITY AND AUTOFILL */
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stTextInput"] label,
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stTextInput"] label p {
    color: #572b3c !important;
    font-size: 18px !important;
    font-weight: 800 !important;
}

div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stTextInput"] input {
    background: #fffdfb !important;
    color: #49333d !important;
    -webkit-text-fill-color: #49333d !important;
    font-size: 18px !important;
    font-weight: 600 !important;
    min-height: 52px !important;
    border: 1.5px solid #b88da0 !important;
}

div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stTextInput"] input::placeholder {
    color: #806a78 !important;
    -webkit-text-fill-color: #806a78 !important;
    opacity: 1 !important;
    font-size: 16px !important;
}

div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stTextInput"] input:-webkit-autofill,
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stTextInput"] input:-webkit-autofill:hover,
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stTextInput"] input:-webkit-autofill:focus {
    -webkit-box-shadow: 0 0 0 1000px #fffdfb inset !important;
    box-shadow: 0 0 0 1000px #fffdfb inset !important;
    -webkit-text-fill-color: #49333d !important;
    caret-color: #49333d !important;
}

div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stFormSubmitButton"] button,
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stButton"] button,
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stFormSubmitButton"] button p,
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stButton"] button p {
    font-size: 19px !important;
    font-weight: 900 !important;
    color: #ffffff !important;
}

.st-key-generate_story_button button {
    min-height: 62px !important;
    background: #914f70 !important;
    color: #ffffff !important;
    border: 1px solid #914f70 !important;
    border-radius: 12px !important;
    font-size: 21px !important;
    font-weight: 900 !important;
    letter-spacing: 0.2px !important;
    box-shadow: 0 5px 14px rgba(105, 54, 79, 0.16) !important;
}

.st-key-generate_story_button button p {
    color: #ffffff !important;
    font-size: 21px !important;
    font-weight: 900 !important;
}

.st-key-generate_story_button button:hover {
    background: #783d5b !important;
    border-color: #783d5b !important;
    transform: translateY(-1px);
}



/* FINAL READABILITY AND NAVIGATION POLISH */

/* Use a readable, consistent sans-serif face for interface text. */
.stApp,
.stApp button,
.stApp input,
.stApp textarea,
.stApp label {
    font-family: 'Lato', 'Source Sans 3', sans-serif !important;
}

/* The two primary authentication actions only. */
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading)
div[data-testid="stFormSubmitButton"] button,
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading)
div[data-testid="stButton"] button {
    min-height: 78px !important;
    font-size: 26px !important;
    padding: 16px 32px !important;
    font-weight: 900 !important;
    text-shadow: 0 0 1px #ffffff !important;
    letter-spacing: 0.3px !important;
    color: #ffffff !important;
    background: #914f70 !important;
    border: 1.5px solid #914f70 !important;
    border-radius: 12px !important;
}

div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading)
div[data-testid="stFormSubmitButton"] button p,
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading)
div[data-testid="stButton"] button p {
    font-size: 23px !important;
    font-weight: 900 !important;
    color: #ffffff !important;
}

/* Keep the circular percentage ring clean: no colored fill behind the number. */
.progress-ring {
    background: transparent !important;
}


/* DASHBOARD NAVIGATION: single clean bar */

.st-key-nav_bar {
    background: #fffdfb;
    border: 1.5px solid #d9bfc7;
    border-radius: 16px;
    box-shadow: 0 2px 10px rgba(74, 44, 64, 0.08);
    padding: 10px 18px;
    margin: 8px 0 18px 0;
}

.st-key-nav_bar [data-testid="stMarkdownContainer"] p {
    margin: 0;
}

.nav-brand-row {
    display: flex;
    align-items: center;
    gap: 8px;
    color: #4a2c40;
    font-family: 'Lato', 'Source Sans 3', sans-serif;
    font-size: 22px;
    font-weight: 900;
    white-space: nowrap;
}

.st-key-nav_bar .st-key-nav_tabs {
    background: #f3e6ec;
    border-radius: 999px;
    padding: 4px;
}

.st-key-nav_bar .st-key-nav_tabs button {
    min-height: 44px !important;
    border-radius: 999px !important;
    border: none !important;
    background: transparent !important;
    color: #6b3f58 !important;
    font-family: 'Lato', 'Source Sans 3', sans-serif !important;
    font-size: 17px !important;
    font-weight: 700 !important;
    box-shadow: none !important;
    padding: 6px 12px !important;
    transform: none !important;
}

.st-key-nav_bar .st-key-nav_tabs button p {
    color: inherit !important;
    font-size: 17px !important;
    font-weight: 700 !important;
}

.st-key-nav_bar .st-key-nav_tabs button:hover {
    background: rgba(169, 127, 147, 0.15) !important;
}

.st-key-nav_bar .st-key-nav_tabs button[data-testid="stBaseButton-primary"] {
    background: #a97f93 !important;
    color: #ffffff !important;
}

.st-key-nav_bar .st-key-nav_tabs button[data-testid="stBaseButton-primary"] p {
    color: #ffffff !important;
}

.st-key-nav_bar .st-key-nav_tabs button[data-testid="stBaseButton-primary"]:hover {
    background: #8f6276 !important;
}

.nav-avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    background: #a97f93;
    color: #ffffff;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'Lato', 'Source Sans 3', sans-serif;
    font-size: 16px;
    font-weight: 900;
}

.nav-user-name {
    color: #4a2c40;
    font-family: 'Lato', 'Source Sans 3', sans-serif;
    font-size: 17px;
    font-weight: 700;
    white-space: nowrap;
}

.st-key-nav_bar .st-key-user_actions button {
    min-height: 40px !important;
    width: 40px;
    background: transparent !important;
    border: 1.5px solid #d9bfc7 !important;
    border-radius: 999px !important;
    color: #6b3f58 !important;
    box-shadow: none !important;
    padding: 0 !important;
    transform: none !important;
}

.st-key-nav_bar .st-key-user_actions button p {
    color: #6b3f58 !important;
    font-size: 20px !important;
    font-weight: 700 !important;
}

.st-key-nav_bar .st-key-user_actions button:hover {
    background: #f3e6ec !important;
}


/* FINAL READABILITY OVERRIDES – keep the existing dreamy cloud background */
.hero-subtitle {
    color: #563747 !important;
    font-size: 18px !important;
    font-weight: 700 !important;
    line-height: 1.6 !important;
}

.form-heading {
    color: #542d42 !important;
    font-weight: 800 !important;
}

.form-description {
    color: #59404c !important;
    font-size: 18px !important;
    font-weight: 700 !important;
    line-height: 1.65 !important;
}

div[data-testid="stWidgetLabel"] p,
div[data-testid="stWidgetLabel"] label,
div[data-testid="stWidgetLabel"] span,
.stSelectbox label,
.stTextInput label,
.stTextArea label,
.stCheckbox label,
.stSelectbox label p,
.stTextInput label p,
.stTextArea label p {
    color: #492638 !important;
    font-size: 19px !important;
    font-weight: 800 !important;
    line-height: 1.5 !important;
}

.stTextInput input,
.stTextArea textarea {
    color: #30212b !important;
    font-size: 18px !important;
    font-weight: 600 !important;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #76636c !important;
    font-size: 17px !important;
    font-weight: 500 !important;
}

div[data-baseweb="select"] div,
div[data-baseweb="select"] span {
    color: #ffffff !important;
    font-size: 17px !important;
    font-weight: 700 !important;
}

div[data-testid="stCheckbox"] label,
div[data-testid="stCheckbox"] label p,
div[data-testid="stCheckbox"] span {
    color: #492638 !important;
    font-size: 17px !important;
    font-weight: 750 !important;
}

.history-heading {
    color: #542d42 !important;
    font-size: 48px !important;
    font-weight: 800 !important;
    line-height: 1.25 !important;
}

.history-subtitle {
    color: #59404c !important;
    font-size: 18px !important;
    font-weight: 650 !important;
    line-height: 1.6 !important;
}

.history-count {
    color: #492638 !important;
    font-size: 19px !important;
    font-weight: 850 !important;
}

.history-card {
    background: rgba(255, 252, 249, 0.97) !important;
    border: 1.5px solid #d8bac8 !important;
    border-left: 5px solid #945d79 !important;
    border-radius: 16px !important;
    box-shadow: 0 7px 20px rgba(73, 38, 56, 0.09) !important;
    padding: 22px 24px !important;
}

.history-card-title {
    color: #542d42 !important;
    font-size: 27px !important;
    font-weight: 800 !important;
    line-height: 1.35 !important;
}

.history-card-meta {
    color: #49333d !important;
    font-size: 16px !important;
    font-weight: 700 !important;
    line-height: 1.9 !important;
}

.history-card-preview {
    color: #382632 !important;
    font-size: 17px !important;
    font-weight: 600 !important;
    line-height: 1.85 !important;
}

.history-empty {
    color: #49333d !important;
    font-size: 17px !important;
    font-weight: 600 !important;
}

.story-reading-body {
    color: #30212b !important;
    font-size: 18px !important;
    font-weight: 500 !important;
    line-height: 2 !important;
}

.nav-brand-row {
    color: #542d42 !important;
    font-weight: 850 !important;
}

.stButton button,
.stFormSubmitButton button,
.stDownloadButton button {
    font-weight: 850 !important;
}

.stButton button p,
.stFormSubmitButton button p,
.stDownloadButton button p {
    font-weight: 850 !important;
}

@media (max-width: 768px) {
    .hero-subtitle,
    .form-description,
    .history-subtitle {
        font-size: 16px !important;
    }

    .history-heading {
        font-size: 36px !important;
    }

    .history-card-title {
        font-size: 23px !important;
    }

    .history-card-meta,
    .history-card-preview {
        font-size: 15px !important;
    }
}



/* TALECRAFT STORY ACTION BUTTONS — MATCHED STYLING */
.st-key-download_generated_story_button button,
.st-key-create_another_story_button button,
.st-key-open_storyvault_from_results_button button {
    background: #914f70 !important;
    background-color: #914f70 !important;
    color: #ffffff !important;
    border: 1px solid #914f70 !important;
    border-radius: 12px !important;
    min-height: 58px !important;
    height: 58px !important;
    padding: 14px 20px !important;
    font-family: 'Lato', 'Source Sans 3', sans-serif !important;
    font-size: 18px !important;
    font-weight: 850 !important;
    letter-spacing: 0.1px !important;
    box-shadow: none !important;
}

.st-key-download_generated_story_button button p,
.st-key-create_another_story_button button p,
.st-key-open_storyvault_from_results_button button p,
.st-key-download_generated_story_button button span,
.st-key-create_another_story_button button span,
.st-key-open_storyvault_from_results_button button span {
    color: #ffffff !important;
    font-size: 18px !important;
    font-weight: 850 !important;
}

.st-key-download_generated_story_button button:hover,
.st-key-create_another_story_button button:hover,
.st-key-open_storyvault_from_results_button button:hover {
    background: #7f405f !important;
    background-color: #7f405f !important;
    border-color: #7f405f !important;
    color: #ffffff !important;
}


.story-format-heading {
    color: #542d42;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 21px;
    font-weight: 800;
    padding: 15px 0 8px;
    margin-top: 15px;
    border-top: 1px solid #d9b5c6;
}


/* FINAL READABILITY IMPROVEMENTS */
.form-heading { font-size: clamp(38px, 4vw, 48px) !important; }
.form-description { font-size: 19px !important; margin-bottom: 34px !important; }
div[data-testid="stWidgetLabel"] p, .stSelectbox label p, .stTextArea label p { font-size: 20px !important; }
div[data-baseweb="select"] > div { min-height: 56px !important; }
div[data-baseweb="select"] div, div[data-baseweb="select"] span { font-size: 18px !important; }
.stTextInput input { min-height: 54px !important; font-size: 18px !important; }
.stTextArea textarea { min-height: 130px !important; font-size: 18px !important; }
div[data-testid="stCheckbox"] label p, div[data-testid="stCheckbox"] span { font-size: 18px !important; line-height: 1.55 !important; }
.story-format-heading { font-size: 24px !important; padding: 19px 0 12px !important; }
.st-key-generate_story_button button { min-height: 64px !important; font-size: 21px !important; }
.story-title { font-size: clamp(38px, 4.5vw, 54px) !important; line-height: 1.22 !important; margin: 18px auto 30px !important; }
.story-output { background: rgba(255,252,249,.98) !important; border: 1.5px solid #dfc5d1 !important; border-left: 6px solid #a87991 !important; border-radius: 18px !important; padding: clamp(24px, 4vw, 46px) !important; color: #382632 !important; font-family: 'Lato', sans-serif !important; font-size: clamp(19px, 1.45vw, 22px) !important; line-height: 2 !important; white-space: pre-wrap !important; overflow-wrap: anywhere !important; }
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) { max-width: 760px !important; padding: 38px 42px !important; }
.auth-heading { font-size: clamp(34px, 3.5vw, 44px) !important; }
.auth-caption, .auth-tagline { font-size: 18px !important; }
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stTextInput"] label p { font-size: 18px !important; }
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stTextInput"] input { min-height: 56px !important; font-size: 18px !important; }
.auth-switch-caption { font-size: 16px !important; }


/* Larger, comfortable typography across the homepage */
.block-container {
    max-width: 1600px !important;
    padding: 1.4rem clamp(1.1rem, 3vw, 3.5rem) 2.5rem !important;
}
.form-heading { font-size: clamp(44px, 4.6vw, 58px) !important; line-height: 1.18 !important; }
.form-description { font-size: clamp(19px, 1.5vw, 22px) !important; line-height: 1.6 !important; }
div[data-testid="stWidgetLabel"] p,
.stSelectbox label p,
.stTextArea label p,
.stTextInput label p { font-size: clamp(20px, 1.45vw, 24px) !important; font-weight: 800 !important; line-height: 1.45 !important; }
div[data-baseweb="select"] > div { min-height: 64px !important; }
div[data-baseweb="select"] div,
div[data-baseweb="select"] span { font-size: 20px !important; }
.stTextInput input { min-height: 62px !important; font-size: 20px !important; }
.stTextArea textarea { min-height: 150px !important; font-size: 20px !important; line-height: 1.65 !important; }
div[data-testid="stCheckbox"] label p,
div[data-testid="stCheckbox"] span,
div[data-testid="stRadio"] label p,
div[data-testid="stRadio"] span { font-size: 20px !important; line-height: 1.6 !important; }
div[data-testid="stRadio"] > label p { font-size: 21px !important; font-weight: 800 !important; }
div[data-testid="stRadio"] div[role="radiogroup"] { gap: 28px !important; }
.story-format-heading { font-size: 27px !important; padding: 23px 0 15px !important; margin-top: 22px !important; }
.stCaption, [data-testid="stCaptionContainer"] p { font-size: 16px !important; line-height: 1.6 !important; }
.st-key-generate_story_button button { min-height: 72px !important; font-size: 23px !important; }

/* Wider and more substantial login / signup panels */
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) {
    width: 100% !important;
    max-width: 1120px !important;
    margin: 12px auto 30px !important;
    padding: clamp(30px, 4vw, 58px) clamp(28px, 5vw, 76px) !important;
    border-radius: 24px !important;
    background: rgba(255, 250, 249, 0.88) !important;
    box-shadow: 0 16px 45px rgba(83, 52, 68, 0.12) !important;
}
.auth-heading { font-size: clamp(40px, 4vw, 54px) !important; line-height: 1.2 !important; }
.auth-caption, .auth-tagline { font-size: clamp(19px, 1.6vw, 22px) !important; line-height: 1.6 !important; }
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stTextInput"] label p { font-size: 21px !important; }
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) div[data-testid="stTextInput"] input { min-height: 66px !important; font-size: 21px !important; }
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading) button { min-height: 66px !important; font-size: 21px !important; }
.auth-switch-caption { font-size: 19px !important; }

/* Story reading comfort */
.story-title { font-size: clamp(42px, 4.6vw, 60px) !important; line-height: 1.2 !important; }
.story-output, .story-reading-body { font-size: clamp(21px, 1.55vw, 24px) !important; line-height: 2 !important; }
@media (max-width: 700px) {
    .block-container { padding-left: 1rem !important; padding-right: 1rem !important; }
    div[data-testid="stRadio"] div[role="radiogroup"] { flex-direction: column !important; gap: 8px !important; }
}


/* FINAL FIX: story-format radio text must remain dark and fully visible */
div[data-testid="stRadio"] label,
div[data-testid="stRadio"] label p,
div[data-testid="stRadio"] label span,
div[data-testid="stRadio"] div[role="radiogroup"] * {
    color: #54243f !important;
    -webkit-text-fill-color: #54243f !important;
    opacity: 1 !important;
    font-size: 20px !important;
    font-weight: 800 !important;
    line-height: 1.5 !important;
}
div[data-testid="stRadio"] div[role="radiogroup"] {
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    gap: 34px !important;
    padding: 10px 4px 12px !important;
}
div[data-testid="stRadio"] input,
div[data-testid="stRadio"] [role="radio"] {
    accent-color: #914f70 !important;
}
div[data-testid="stRadio"] [data-baseweb="radio"] > div:first-child {
    border-color: #914f70 !important;
}

/* Login and Create Account: larger, high-contrast, easy-to-read buttons */
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading)
 div[data-testid="stFormSubmitButton"] button,
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading)
 div[data-testid="stButton"] button {
    width: 100% !important;
    min-height: 78px !important;
    padding: 18px 24px !important;
    background: #754064 !important;
    border: 2px solid #754064 !important;
    border-radius: 14px !important;
    color: #ffffff !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading)
 div[data-testid="stFormSubmitButton"] button p,
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading)
 div[data-testid="stButton"] button p,
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading)
 div[data-testid="stFormSubmitButton"] button span,
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading)
 div[data-testid="stButton"] button span {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    font-size: 23px !important;
    font-weight: 900 !important;
    line-height: 1.35 !important;
}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading)
 div[data-testid="stFormSubmitButton"] button:hover,
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading)
 div[data-testid="stButton"] button:hover {
    background: #60314f !important;
    border-color: #60314f !important;
}
.auth-switch-caption {
    color: #54243f !important;
    font-size: 20px !important;
    font-weight: 700 !important;
    margin: 20px 0 14px !important;
}


/* Larger, high-contrast text inside Streamlit dropdown option menus */
div[data-baseweb="popover"] [role="option"],
div[data-baseweb="popover"] [role="option"] *,
ul[role="listbox"] li, ul[role="listbox"] li *,
div[role="listbox"] [role="option"],
div[role="listbox"] [role="option"] * {
    font-size: 21px !important;
    line-height: 1.55 !important;
    font-weight: 700 !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}
div[data-baseweb="popover"] [role="option"],
ul[role="listbox"] li,
div[role="listbox"] [role="option"] { padding: 12px 16px !important; min-height: 48px !important; }
div[data-baseweb="select"] > div { min-height: 68px !important; }
div[data-baseweb="select"] div, div[data-baseweb="select"] span { font-size: 21px !important; }



/* STORYVAULT: show only title and the four selected preferences. */
.history-card {
    padding: 28px 30px !important;
    margin: 0 !important;
}
.history-card-title {
    color: #542d42 !important;
    font-family: 'Playfair Display', serif !important;
    font-size: clamp(30px, 2.4vw, 36px) !important;
    font-weight: 800 !important;
    line-height: 1.35 !important;
    margin-bottom: 20px !important;
}
.history-card-meta {
    display: flex !important;
    flex-wrap: wrap !important;
    gap: 14px 28px !important;
    color: #49333d !important;
    font-family: 'Lato', sans-serif !important;
    font-size: clamp(19px, 1.45vw, 22px) !important;
    font-weight: 650 !important;
    line-height: 1.6 !important;
}
.history-preference { white-space: normal !important; }
.history-preference b { color: #542d42 !important; font-weight: 900 !important; }

/* StoryVault action buttons: larger labels and comfortable click targets. */
[class*="st-key-read_story_"] button,
[class*="st-key-download_story_"] button {
    min-height: 68px !important;
    padding: 16px 26px !important;
    font-size: 22px !important;
    font-weight: 900 !important;
}
[class*="st-key-read_story_"] button p,
[class*="st-key-download_story_"] button p {
    color: #ffffff !important;
    font-size: 22px !important;
    font-weight: 900 !important;
}

/* Login and Create Account: make the button labels as prominent as the buttons. */
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading)
div[data-testid="stFormSubmitButton"] button p,
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading)
div[data-testid="stButton"] button p {
    color: #ffffff !important;
    font-size: 25px !important;
    font-weight: 900 !important;
    line-height: 1.35 !important;
}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading)
div[data-testid="stFormSubmitButton"] button,
div[data-testid="stVerticalBlockBorderWrapper"]:has(.auth-heading)
div[data-testid="stButton"] button {
    min-height: 82px !important;
    padding: 18px 30px !important;
}

</style>
""", unsafe_allow_html=True)




def validate_password(password):

    if len(password) < 8:
        return "Password must contain at least 8 characters."
    if not re.search(r"[A-Z]", password):
        return "Include at least one uppercase letter."
    if not re.search(r"[a-z]", password):
        return "Include at least one lowercase letter."
    if not re.search(r"\d", password):
        return "Include at least one number."
    if not re.search(r"[^A-Za-z0-9]", password):
        return "Include at least one special character."
    if len(password.encode("utf-8")) > 72:
        return "Password must not exceed 72 bytes."
    return None


def register_user(username, email, password):

    database = SessionLocal()
    try:
        existing_user = database.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()

        if existing_user:
            return False, "Username or email already exists."

        new_user = User(
            username=username,
            email=email,
            hashed_password=hash_password(password)
        )
        database.add(new_user)
        database.commit()
        return True, "Account created successfully!"

    except Exception:
        database.rollback()
        return False, "Unable to create account. Please try again."
    finally:
        database.close()


def authenticate_user(login_id, password):

    database = SessionLocal()
    try:
        user = database.query(User).filter(
            (User.username == login_id) | (User.email == login_id.lower())
        ).first()

        if user and verify_password(password, user.hashed_password):
            return user.username
        return None
    finally:
        database.close()


def show_auth_decorations():

    st.markdown(
        """
        <div class="tale-decoration tale-decoration-top">
            <svg viewBox="0 0 340 210" xmlns="http://www.w3.org/2000/svg">
                <g fill="none" stroke="#b77f9b" stroke-width="2.2"
                   stroke-linecap="round" opacity="0.48">
                    <path d="M-10 165 C65 125 75 55 155 12"/>
                    <path d="M40 139 C22 104 18 77 25 48"/>
                    <path d="M76 104 C110 98 135 78 148 52"/>
                    <path d="M113 65 C105 38 108 19 121 1"/>
                    <path d="M42 139 C67 137 86 146 99 164"/>
                    <path d="M76 104 C54 82 45 61 47 39"/>
                    <path d="M113 65 C143 70 164 63 184 45"/>
                    <path d="M155 12 C181 30 198 33 224 26"/>
                </g>
                <g fill="#c995ad" opacity="0.35">
                    <ellipse cx="23" cy="53" rx="10" ry="25" transform="rotate(-25 23 53)"/>
                    <ellipse cx="49" cy="39" rx="10" ry="25" transform="rotate(22 49 39)"/>
                    <ellipse cx="83" cy="101" rx="11" ry="27" transform="rotate(55 83 101)"/>
                    <ellipse cx="119" cy="12" rx="10" ry="25" transform="rotate(15 119 12)"/>
                    <ellipse cx="146" cy="55" rx="10" ry="26" transform="rotate(48 146 55)"/>
                    <ellipse cx="98" cy="160" rx="10" ry="25" transform="rotate(65 98 160)"/>
                    <ellipse cx="193" cy="29" rx="10" ry="24" transform="rotate(80 193 29)"/>
                </g>
            </svg>
        </div>

        <div class="tale-decoration tale-decoration-bottom">
            <svg viewBox="0 0 360 250" xmlns="http://www.w3.org/2000/svg">
                <g fill="none" stroke="#b77f9b" stroke-width="2.2"
                   stroke-linecap="round" opacity="0.48">
                    <path d="M15 235 C95 198 150 135 190 35"/>
                    <path d="M65 205 C44 173 38 145 45 119"/>
                    <path d="M105 172 C140 170 165 151 177 126"/>
                    <path d="M143 126 C132 97 137 73 153 52"/>
                    <path d="M65 205 C92 205 113 218 127 239"/>
                    <path d="M105 172 C82 149 72 128 75 105"/>
                    <path d="M143 126 C171 133 195 126 214 108"/>
                </g>
                <g fill="#c995ad" opacity="0.35">
                    <ellipse cx="44" cy="123" rx="10" ry="25" transform="rotate(-20 44 123)"/>
                    <ellipse cx="76" cy="107" rx="10" ry="25" transform="rotate(24 76 107)"/>
                    <ellipse cx="110" cy="171" rx="11" ry="27" transform="rotate(58 110 171)"/>
                    <ellipse cx="153" cy="54" rx="10" ry="25" transform="rotate(18 153 54)"/>
                    <ellipse cx="177" cy="126" rx="10" ry="25" transform="rotate(52 177 126)"/>
                    <ellipse cx="126" cy="236" rx="10" ry="25" transform="rotate(68 126 236)"/>
                    <ellipse cx="208" cy="110" rx="10" ry="24" transform="rotate(75 208 110)"/>
                </g>
            </svg>
        </div>

        <div class="tale-book-decoration">
            <svg viewBox="0 0 150 100" xmlns="http://www.w3.org/2000/svg">
                <g fill="none" stroke="#a97891" stroke-width="2.5"
                   stroke-linejoin="round" opacity="0.36">
                    <path d="M12 30 Q43 18 73 35 L73 82 Q43 65 12 77 Z"/>
                    <path d="M73 35 Q103 18 138 30 L138 77 Q103 65 73 82 Z"/>
                    <path d="M73 35 L73 82"/>
                    <path d="M22 40 Q44 34 61 44 M22 50 Q44 44 61 54
                             M84 44 Q106 34 128 40 M84 54 Q106 44 128 50"/>
                </g>
            </svg>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_signup():

    show_auth_decorations()

    st.markdown(
        """
        <div class="auth-tagline">
            A world of stories is just a page away.
        </div>
        """,
        unsafe_allow_html=True
    )

    left_space, center_col, right_space = st.columns([0.25, 3.5, 0.25])

    with center_col:

        with st.container(border=True):

            st.markdown(
                """
                <div class="auth-book-icon">📖</div>
                <div class="auth-heading">Create Your Account</div>
                <div class="auth-caption">
                    Join TaleCraft and bring your imagination to life.
                </div>
                """,
                unsafe_allow_html=True
            )

            with st.form("signup_form"):

                username = st.text_input(
                    "Username",
                    placeholder="Choose a username"
                )

                email = st.text_input(
                    "Email Address",
                    placeholder="Enter your email"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Create a strong password"
                )

                confirm_password = st.text_input(
                    "Confirm Password",
                    type="password",
                    placeholder="Enter your password again"
                )

                submitted = st.form_submit_button(
                    "Create Account",
                    use_container_width=True
                )

                if submitted:

                    username = username.strip()
                    email = email.strip().lower()

                    if not username or not email or not password or not confirm_password:
                        st.error("Please fill in all fields.")

                    elif len(username) < 3 or len(username) > 50:
                        st.error("Username must contain 3–50 characters.")

                    elif not re.fullmatch(r"[A-Za-z0-9_.-]+", username):
                        st.error(
                            "Username can contain letters, numbers, "
                            "dots, underscores and hyphens only."
                        )

                    elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                        st.error("Please enter a valid email address.")

                    elif password != confirm_password:
                        st.error("Passwords do not match.")

                    else:

                        password_error = validate_password(password)

                        if password_error:
                            st.error(password_error)

                        else:

                            success, message = register_user(
                                username,
                                email,
                                password
                            )

                            if success:
                                st.success(message)
                                st.session_state.auth_page = "login"
                                st.rerun()
                            else:
                                st.error(message)

            st.markdown(
                """
                <div class="auth-divider"></div>
                <div class="auth-switch-caption">
                    Already have an account?
                </div>
                """,
                unsafe_allow_html=True
            )

            if st.button(
                "Log In",
                key="signup_login_button",
                use_container_width=True
            ):
                st.session_state.auth_page = "login"
                st.rerun()


def show_login():

    show_auth_decorations()

    st.markdown(
        """
        <div class="auth-tagline">
            A world of stories is just a page away.
        </div>
        """,
        unsafe_allow_html=True
    )

    left_space, center_col, right_space = st.columns([0.25, 3.5, 0.25])

    with center_col:

        with st.container(border=True):

            st.markdown(
                """
                <div class="auth-book-icon">📖</div>
                <div class="auth-heading">Welcome to TaleCraft</div>
                <div class="auth-caption">
                    Log in to continue your storytelling journey.
                </div>
                """,
                unsafe_allow_html=True
            )

            with st.form("login_form"):

                login_id = st.text_input(
                    "Username or Email",
                    placeholder="Enter your username or email"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    placeholder="Enter your password"
                )

                submitted = st.form_submit_button(
                    "Log In",
                    use_container_width=True
                )

                if submitted:

                    if not login_id.strip() or not password:
                        st.error("Please enter your login details.")

                    else:

                        username = authenticate_user(
                            login_id.strip(),
                            password
                        )

                        if username:
                            st.session_state.authenticated = True
                            st.session_state.current_user = username
                            st.session_state.page = "home"
                            st.rerun()
                        else:
                            st.error("Invalid username/email or password.")

            st.markdown(
                """
                <div class="auth-divider"></div>
                <div class="auth-switch-caption">
                    New to TaleCraft?
                </div>
                """,
                unsafe_allow_html=True
            )

            if st.button(
                "Create an Account",
                key="login_signup_button",
                use_container_width=True
            ):
                st.session_state.auth_page = "signup"
                st.rerun()



def show_header():

    current_page = st.session_state.page

    with st.container(key="nav_bar"):

        brand_col, tabs_col, user_col = st.columns(
            [2.2, 3.2, 2.6],
            vertical_alignment="center"
        )

        with brand_col:
            st.markdown(
                '<div class="nav-brand-row">📖 TaleCraft</div>',
                unsafe_allow_html=True
            )

        with tabs_col:
            with st.container(key="nav_tabs"):
                home_col, vault_col = st.columns(2, gap="small")

                with home_col:
                    if st.button(
                        "⌂  Home",
                        key="nav_home",
                        type="primary" if current_page == "home" else "secondary",
                        use_container_width=True
                    ):
                        st.session_state.page = "home"
                        st.rerun()

                with vault_col:
                    if st.button(
                        "▣  StoryVault",
                        key="nav_history",
                        type="primary" if current_page == "history" else "secondary",
                        use_container_width=True
                    ):
                        st.session_state.page = "history"
                        st.rerun()

        with user_col:
            with st.container(key="user_actions"):
                spacer_col, logout_col = st.columns(
                    [3, 1],
                    gap="small",
                    vertical_alignment="center"
                )

                with logout_col:
                    if st.button(
                        "⇥",
                        key="logout_button",
                        help="Log out",
                        use_container_width=True
                    ):
                        st.session_state.authenticated = False
                        st.session_state.current_user = None
                        st.session_state.page = "home"
                        st.session_state.story = ""
                        st.session_state.preferences = {}
                        st.session_state.auth_page = "login"
                        st.rerun()

    st.html("""
    <div class="hero">
        <div class="hero-title">
            📖 TaleCraft <span style="color:#c69b66;">✦</span>
        </div>
        <div class="hero-subtitle">
            An AI-Powered Multi-Agent Story Generation Platform
        </div>
        <div class="hero-divider"></div>
    </div>
    """)


def save_story(preferences, generated_story, username):

    database = SessionLocal()
    try:
        user = database.query(User).filter(User.username == username).first()
        if user is None:
            raise ValueError("The signed-in user could not be found.")

        new_story = Story(
            user_id=user.id,
            genre=preferences["genre"],
            language=preferences["language"],
            theme=preferences["theme"],
            ending_type=preferences["ending_type"],
            story_length=preferences["story_length"],
            let_ai_decide_theme=preferences["let_ai_decide_theme"],
            generated_story=generated_story
        )
        database.add(new_story)
        database.commit()
        database.refresh(new_story)
        return new_story.id
    except Exception:
        database.rollback()
        raise
    finally:
        database.close()



def show_home():

    show_header()

    with st.container(border=True):

        st.html("""
        <div class="form-heading">Create Your Story</div>

        <div class="form-description">
            Choose your preferences and let AI transform your imagination into a story.
        </div>
        """)

        story_prompt = st.text_area(
            "✎ What story do you imagine?",
            placeholder="Describe your story idea...",
            height=110,
            key="story_prompt"
        )

        col1, col2 = st.columns(2, gap="large")

        with col1:

            genre = st.selectbox(
                "📖 Genre",
                [
                    "Fantasy",
                    "Romance",
                    "Mystery",
                    "Thriller",
                    "Adventure",
                    "Science Fiction",
                    "Horror",
                    "Comedy",
                    "Drama",
                    "Historical Fiction"
                ],
                key="genre"
            )

        with col2:

            language = st.selectbox(
                "🌐 Language",
                [
                    "English",
                    "Tamil",
                    "Hindi",
                    "Malayalam",
                    "Telugu",
                    "Kannada",
                    "French",
                    "Spanish"
                ],
                key="language"
            )

        col3, col4 = st.columns(2, gap="large")

        with col3:

            ending = st.selectbox(
                "⚑ Ending Type",
                [
                    "Happy Ending",
                    "Sad Ending",
                    "Unexpected Twist",
                    "Open Ending",
                    "Inspirational Ending",
                    "Bittersweet"
                ],
                key="ending"
            )

        with col4:

            length = st.selectbox(
                "▤ Story Length",
                [
                    "Short Story",
                    "Medium Story",
                    "Long Story",
                    "Novel"
                ],
                key="length"
            )


        st.html("""
        <div class="theme-heading-row">

            <div class="theme-heading-line"></div>

            <div class="theme-heading-pill">
                <span>◆</span>
                <span>Story Theme (Optional)</span>
            </div>

            <div class="theme-heading-line"></div>

        </div>
        """)

        ai_theme = st.checkbox(
            "✨ Let AI decide the theme",
            key="ai_theme"
        )

        theme = st.text_input(
            "Story Theme",
            placeholder="Friendship, Betrayal, Courage, Love...",
            disabled=ai_theme,
            label_visibility="collapsed",
            key="story_theme"
        )

        st.markdown(
            '<div class="story-format-heading">💬 Story Format</div>',
            unsafe_allow_html=True
        )

        story_format = st.radio(
            "Choose how your story should be written",
            options=["Normal Story", "Dialogue Story"],
            index=0,
            horizontal=True,
            key="story_format_choice",
            help=(
                "Normal Story uses conventional paragraphs and natural dialogue. "
                "Dialogue Story combines narration with clearly labelled character speech."
            )
        )
        dialogue_format = story_format == "Dialogue Story"

        st.caption(
            "Normal Story: traditional paragraph-style storytelling.  "
            "Dialogue Story: narration with character names and their spoken lines."
        )

        st.write("")

        if st.button(
            "✦ Generate My Story ✦",
            use_container_width=True,
            key="generate_story_button"
        ):

            if not story_prompt.strip():

                st.warning("Please enter your story idea.")

            elif not any(char.isalpha() for char in story_prompt):

                st.warning(
                    "Please enter a valid story idea using letters. "
                    "Numbers and special characters alone are not allowed."
                )

            elif not ai_theme and not theme.strip():

                st.warning(
                    "Please enter a theme or select Let AI decide the theme."
                )

            else:

                st.session_state.preferences = {
                    "story_hints": story_prompt.strip(),
                    "genre": genre,
                    "language": language,
                    "ending_type": ending,
                    "story_length": length,
                    "theme": None if ai_theme else theme.strip(),
                    "let_ai_decide_theme": ai_theme,
                    "dialogue_format": dialogue_format
                }

                st.session_state.story = ""
                st.session_state.page = "loading"

                st.rerun()

    st.html("""
    <div class="footer">
        ✦ TaleCraft | Powered by Gemini AI ✦
        <br>
        Where imagination finds its words.
    </div>
    """)



def extract_story_title(story):
    """Extract the AI-generated title from the TITLE: first line."""
    if not story or not story.strip():
        return "A TaleCraft Story", ""
    lines = story.strip().splitlines()
    first = next((i for i, line in enumerate(lines) if line.strip()), None)
    if first is None:
        return "A TaleCraft Story", ""
    match = re.match(r"^TITLE\s*:\s*(.+)$", lines[first].strip(), re.IGNORECASE)
    if match:
        title = match.group(1).strip().strip("\"'“”‘’*_ ")
        body = "\n".join(lines[first + 1:]).strip()
        if title and body:
            return title, body
    # Backward compatibility with older stories that use a plain title line.
    title = lines[first].strip().strip("#* _\"'“”‘’")
    if len(title.split()) <= 14 and len(title) <= 120 and first + 1 < len(lines) and not lines[first + 1].strip():
        body = "\n".join(lines[first + 2:]).strip()
        if body:
            return title, body
    return "A TaleCraft Story", story.strip()


def render_loading_progress(progress, stage, note):

    progress = max(0, min(100, int(progress)))

    st.html(f"""
    <div class="loading-overlay">
      <div class="loading-container">

        <div class="progress-ring"
             style="--progress:{progress * 3.6}deg;">

            <div class="progress-value">
                {progress}%
            </div>

        </div>

        <div class="loading-title">
            Creating Your Story
        </div>

        <div class="loading-stage">
            {html.escape(stage)}
        </div>

        <div class="loading-note">
            {html.escape(note)}
        </div>

      </div>
    </div>
    """)



def show_loading():

    show_header()

    progress_area = st.empty()

    stages = [

        (0, "Understanding your story idea..."),

        (18, "Planning the storyline and key events..."),

        (38, "Developing characters and their motivations..."),

        (60, "Writing scenes and bringing the story to life..."),

        (82, "Reviewing continuity, language and story flow..."),

        (95, "Putting the final touches on your story...")

    ]

    try:

        start_time = time.monotonic()

        with ThreadPoolExecutor(max_workers=1) as executor:

            future = executor.submit(
                generate_story_workflow,
                st.session_state.preferences
            )

            while not future.done():

                elapsed = time.monotonic() - start_time

                estimated_progress = min(
                    94,
                    int(6 + 89 * (1 - math.exp(-elapsed / 48)))
                )

                current_stage = stages[0][1]

                for threshold, stage_text in stages:

                    if estimated_progress >= threshold:
                        current_stage = stage_text

                with progress_area.container():

                    render_loading_progress(
                        estimated_progress,
                        current_stage,
                        "Our AI agents are working together. This percentage is an estimate."
                    )

                time.sleep(0.45)

            story = future.result()

        if not story or not story.strip():

            raise ValueError(
                "The story workflow returned an empty story."
            )

        with progress_area.container():

            render_loading_progress(
                100,
                "Your story is ready!",
                "Story generation completed successfully."
            )

        save_story(
            st.session_state.preferences,
            story,
            st.session_state.current_user
        )

        st.session_state.story = story
        st.session_state.page = "results"

        time.sleep(0.6)

        st.rerun()

    except Exception as error:

        progress_area.empty()

        st.warning(
            "We couldn't complete your story right now. "
            "Gemini may be temporarily unavailable."
        )

        st.info(
            "Your story preferences are saved. "
            "Please try generating again."
        )

        with st.expander("Technical error details"):

            st.code(str(error))

        if st.button(
            "↻ Try Generating Again",
            use_container_width=True
        ):

            st.rerun()



def show_results():

    show_header()

    st.success(
        "Your story has been generated successfully!"
    )

    story = st.session_state.story

    story_title, story_body = extract_story_title(story)

    safe_title = html.escape(story_title)

    safe_story = html.escape(
        story_body if story_body else story
    )

    st.html(f"""
    <div class="story-title">
        {safe_title}
    </div>
    """)

    st.html(f"""
    <div class="story-output">
        {safe_story}
    </div>
    """)

    st.write("")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.download_button(
            "⬇️ Download Your Story",
            data=story,
            file_name="TaleCraft_Story.txt",
            mime="text/plain",
            use_container_width=True,
            key="download_generated_story_button"
        )

    with col2:

        if st.button(
            "✎ Create Another Story",
            use_container_width=True,
            key="create_another_story_button"
        ):

            st.session_state.story = ""
            st.session_state.page = "home"

            st.rerun()

    with col3:
        if st.button(
            "📚 Open StoryVault",
            use_container_width=True,
            key="open_storyvault_from_results_button"
        ):
            st.session_state.page = "history"
            st.rerun()

    st.html("""
    <div class="footer">
        ✦ TaleCraft | Your imagination, beautifully written ✦
    </div>
    """)



def get_current_user_record(database):
    return database.query(User).filter(
        User.username == st.session_state.current_user
    ).first()


def show_history():

    show_header()
    st.markdown(
        '<div class="history-heading">📚 My StoryVault</div>'
        '<div class="history-subtitle">Your personal library — revisit, read and download the stories you have created.</div>',
        unsafe_allow_html=True
    )

    database = SessionLocal()
    try:
        user = get_current_user_record(database)
        if user is None:
            st.error("Your account could not be found. Please log in again.")
            return

        stories = (
            database.query(Story)
            .filter(Story.user_id == user.id)
            .order_by(Story.id.desc())
            .all()
        )

        if not stories:
            st.markdown(
                """
                <div class="history-empty">
                    <div style="font-size:48px;">📖</div>
                    <h3 style="color:#572b3c;font-family:'Playfair Display',serif;font-size:27px;">Your StoryVault is waiting</h3>
                    <p style="color:#594451;font-size:17px;">Your generated stories will appear here. Create your first story to start building your personal library.</p>
                </div>
                """,
                unsafe_allow_html=True
            )
            if st.button("Create Your First Story", use_container_width=True):
                st.session_state.page = "home"
                st.rerun()
            return

        st.markdown(
            f'<div class="history-count">{len(stories)} saved {"story" if len(stories) == 1 else "stories"}</div>',
            unsafe_allow_html=True
        )

        for record in stories:
            title, body = extract_story_title(record.generated_story or "")
            with st.container(border=True):
                st.markdown(
                    f"""
                    <div class="history-card">
                        <div class="history-card-title">📖 {html.escape(title)}</div>
                        <div class="history-card-meta">
                            <span class="history-preference"><b>Genre:</b> {html.escape(record.genre or 'Not specified')}</span>
                            <span class="history-preference"><b>Language:</b> {html.escape(record.language or 'Not specified')}</span>
                            <span class="history-preference"><b>Ending:</b> {html.escape(record.ending_type or 'Not specified')}</span>
                            <span class="history-preference"><b>Length:</b> {html.escape(record.story_length or 'Not specified')}</span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                read_col, download_col, spacer_col = st.columns([1.5, 1.5, 4], gap="medium")
                with read_col:
                    if st.button("Read Story", key=f"read_story_{record.id}", use_container_width=True):
                        st.session_state.selected_story_id = record.id
                        st.session_state.page = "read_story"
                        st.rerun()
                with download_col:
                    st.download_button(
                        "Download",
                        data=record.generated_story or "",
                        file_name=f"TaleCraft_Story_{record.id}.txt",
                        mime="text/plain",
                        key=f"download_story_{record.id}",
                        use_container_width=True
                    )
    finally:
        database.close()


def show_saved_story():

    show_header()
    database = SessionLocal()
    try:
        user = get_current_user_record(database)
        if user is None:
            st.error("Your account could not be found.")
            return

        record = (
            database.query(Story)
            .filter(
                Story.id == st.session_state.get("selected_story_id"),
                Story.user_id == user.id
            )
            .first()
        )

        if record is None:
            st.error("This story could not be found in your library.")
            if st.button("Back to My Stories"):
                st.session_state.page = "history"
                st.rerun()
            return

        title, body = extract_story_title(record.generated_story or "")
        st.markdown(
            f'<div class="story-title">{html.escape(title)}</div>',
            unsafe_allow_html=True
        )
        st.markdown(
            f'<div class="story-reading-card"><div class="story-reading-body">{html.escape(body)}</div></div>',
            unsafe_allow_html=True
        )
        st.download_button(
            "⬇️ Download This Story",
            data=record.generated_story or "",
            file_name=f"TaleCraft_Story_{record.id}.txt",
            mime="text/plain",
            use_container_width=True,
            key="download_this_story_button"
        )
        if st.button(
            "← Back to My Stories",
            key="back_to_my_stories_button",
            use_container_width=True
        ):
            st.session_state.page = "history"
            st.rerun()
    finally:
        database.close()



if not st.session_state.authenticated:

    if st.session_state.auth_page == "signup":
        show_signup()
    else:
        show_login()

else:

    if st.session_state.page == "home":
        show_home()

    elif st.session_state.page == "loading":
        show_loading()

    elif st.session_state.page == "results":
        show_results()

    elif st.session_state.page == "history":
        show_history()

    elif st.session_state.page == "read_story":
        show_saved_story()

        
