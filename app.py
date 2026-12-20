
import os
import io
import re
from datetime import date, timedelta
from xml.sax.saxutils import escape

import streamlit as st
from groq import Groq
from dotenv import load_dotenv

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER

load_dotenv()

# ==========================================
# CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Musafirly | AI Smart Journey Assistant",
    page_icon="logo.webp",
    layout="wide",
    initial_sidebar_state="collapsed"
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

POPULAR_DESTINATIONS = [
    ("Paris", "France", "photo-1502602898657-3e91760cbb34"),
    ("Santorini", "Greece", "photo-1570077188670-e3a8d69ac5ff"),
    ("Tokyo", "Japan", "photo-1540959733332-eab4deabeeaf"),
    ("Dubai", "UAE", "photo-1512453979798-5ea266f8880c"),
    ("Rome", "Italy", "photo-1552832230-c0197dd311b5"),
    ("Istanbul", "Turkey", "photo-1524231757912-21f4fe3a7200"),
    ("Interlaken", "Switzerland", "photo-1531366936337-7c912a4589a7"),
    ("Malé", "Maldives", "photo-1514282401047-d79a71a590e8")
]

# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "page": "home",
    "selected_destination": "",
    "travel_result": "",
    "trip_data": {},
    "history": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def navigate(page):
    current = st.session_state.page

    if current != page:
        st.session_state.history.append(current)

    st.session_state.page = page
    st.rerun()


def go_back():
    if st.session_state.history:
        previous = st.session_state.history.pop()
        st.session_state.page = previous
    else:
        st.session_state.page = "home"

    st.rerun()


# ==========================================
# CUSTOM CSS
# ==========================================

st.html("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');

:root {
    --green: #123B35;
    --dark-green: #0C2F2B;
    --gold: #D49A55;
    --text: #263B35;
    --muted: #64748B;
    --background: #F8FAFC;
    --white: #FFFFFF;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif !important;
}

.stApp {
    background: var(--background);
    color: var(--text) !important;
}

.block-container {
    max-width: 1250px;
    padding: 1.5rem 2rem 3rem;
}

header[data-testid="stHeader"] {
    background: transparent;
}

/* ==========================================
   GENERAL TEXT
========================================== */

.stMarkdown,
.stMarkdown p,
.stMarkdown li,
.stText {
    color: var(--text) !important;
}

h1, h2, h3, h4, h5 {
    color: var(--dark-green) !important;
    font-family: 'DM Sans', sans-serif;
}

.brand-tagline {
    color: #64748B !important;
    font-size: 11px;
    margin-top: 2px;
}

/* ==========================================
   HEADER
========================================== */

.brand-name {
    font-size: 40px;
    font-weight: 800;
    color: #123B35 !important;
    letter-spacing: 0.5px;
    line-height: 1.15;
}

/* ==========================================
   BUTTONS
========================================== */

div.stButton > button {
    background-color: var(--green) !important;
    color: var(--white) !important;
    -webkit-text-fill-color: var(--white) !important;
    border: 1px solid var(--green) !important;
    border-radius: 9px !important;
    font-weight: 600 !important;
    min-height: 42px;
    transition: all .2s ease;
}

div.stButton > button p,
div.stButton > button span {
    color: var(--white) !important;
    -webkit-text-fill-color: var(--white) !important;
}

div.stButton > button:hover {
    background-color: var(--gold) !important;
    border-color: var(--gold) !important;
}

div.stDownloadButton > button {
    background-color: var(--green) !important;
    color: var(--white) !important;
    -webkit-text-fill-color: var(--white) !important;
    border-radius: 9px !important;
    border: 1px solid var(--green) !important;
    min-height: 45px;
}

div.stDownloadButton > button p,
div.stDownloadButton > button span {
    color: var(--white) !important;
    -webkit-text-fill-color: var(--white) !important;
}

/* ==========================================
   FORMS
========================================== */

div[data-testid="stForm"] {
    background: var(--white) !important;
    border: 1px solid #E5E9ED;
    border-radius: 15px;
    padding: 23px;
}

/* All widget labels */

div[data-testid="stWidgetLabel"],
div[data-testid="stWidgetLabel"] *,
div[data-testid="stForm"] label,
div[data-testid="stForm"] label p {
    color: #123B35 !important;
    -webkit-text-fill-color: #123B35 !important;
    opacity: 1 !important;
    visibility: visible !important;
    font-weight: 700 !important;
    font-size: 14px !important;
}

/* ==========================================
   SEARCH DESTINATION - STRONG VISIBILITY FIX
========================================== */

.st-key-destination_search {
    width: 100% !important;
    display: block !important;
    visibility: visible !important;
    opacity: 1 !important;
}

.st-key-destination_search label,
.st-key-destination_search label p,
.st-key-destination_search [data-testid="stWidgetLabel"],
.st-key-destination_search [data-testid="stWidgetLabel"] p {
    color: #123B35 !important;
    -webkit-text-fill-color: #123B35 !important;
    visibility: visible !important;
    opacity: 1 !important;
    font-size: 15px !important;
    font-weight: 800 !important;
    display: block !important;
    margin-bottom: 7px !important;
}

.st-key-destination_search [data-baseweb="input"],
.st-key-destination_search [data-baseweb="base-input"] {
    background: #FFFFFF !important;
    border: 1.5px solid #A8BDB3 !important;
    border-radius: 10px !important;
    min-height: 48px !important;
    opacity: 1 !important;
}

.st-key-destination_search input {
    background: #FFFFFF !important;
    color: #123B35 !important;
    -webkit-text-fill-color: #123B35 !important;
    caret-color: #123B35 !important;
    border-radius: 10px !important;
    min-height: 46px !important;
    font-size: 15px !important;
    opacity: 1 !important;
    visibility: visible !important;
}

.st-key-destination_search input::placeholder {
    color: #78877F !important;
    -webkit-text-fill-color: #78877F !important;
    opacity: 1 !important;
}

.st-key-destination_search input:focus {
    border-color: #123B35 !important;
    box-shadow: 0 0 0 2px rgba(18,59,53,0.12) !important;
}
/* Fix dark grey background while typing */

.st-key-destination_search input,
.st-key-destination_search input:focus,
.st-key-destination_search input:hover,
.st-key-destination_search input:active,
.st-key-destination_search input:autofill,
.st-key-destination_search input:-webkit-autofill,
.st-key-destination_search input:-webkit-autofill:hover,
.st-key-destination_search input:-webkit-autofill:focus {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    color: #123B35 !important;
    -webkit-text-fill-color: #123B35 !important;
    caret-color: #123B35 !important;
    box-shadow: 0 0 0 1000px #FFFFFF inset !important;
    transition: background-color 999999s ease-in-out 0s !important;
}

.st-key-destination_search [data-baseweb="input"],
.st-key-destination_search [data-baseweb="base-input"] {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
}
/* ==========================================
   OTHER INPUTS
========================================== */

div[data-testid="stTextInput"] [data-baseweb="input"],
div[data-testid="stTextArea"] [data-baseweb="textarea"],
div[data-testid="stNumberInput"] [data-baseweb="input"],
div[data-testid="stDateInput"] [data-baseweb="input"] {
    background: #FFFFFF !important;
    border: 1px solid #CBD5D1 !important;
    border-radius: 8px !important;
}

div[data-testid="stTextInput"] input,
div[data-testid="stTextArea"] textarea,
div[data-testid="stNumberInput"] input,
div[data-testid="stDateInput"] input {
    background-color: #FFFFFF !important;
    color: #263B35 !important;
    -webkit-text-fill-color: #263B35 !important;
    caret-color: #123B35 !important;
    border-radius: 8px !important;
    font-size: 14px !important;
    opacity: 1 !important;
}

div[data-testid="stTextInput"] input::placeholder,
div[data-testid="stTextArea"] textarea::placeholder {
    color: #78877F !important;
    -webkit-text-fill-color: #78877F !important;
    opacity: 1 !important;
}

div[data-testid="stTextInput"] input:focus,
div[data-testid="stTextArea"] textarea:focus {
    border-color: #123B35 !important;
    box-shadow: 0 0 0 1px #123B35 !important;
}

/* Number input */

div[data-testid="stNumberInput"] input {
    background: #FFFFFF !important;
    color: #263B35 !important;
    -webkit-text-fill-color: #263B35 !important;
    border: 1px solid #CBD5D1 !important;
    border-radius: 8px !important;
}

div[data-testid="stNumberInput"] button {
    background: #FFFFFF !important;
    color: #123B35 !important;
    border-color: #CBD5D1 !important;
}

div[data-testid="stNumberInput"] button svg {
    color: #123B35 !important;
    fill: #123B35 !important;
}

/* Date input */

div[data-testid="stDateInput"] input,
div[data-testid="stDateInput"] div[data-baseweb="input"] {
    background: #FFFFFF !important;
    color: #263B35 !important;
    -webkit-text-fill-color: #263B35 !important;
    border: 1px solid #CBD5D1 !important;
    border-radius: 8px !important;
    color-scheme: light !important;
}

div[data-testid="stDateInput"] input::placeholder {
    color: #78877F !important;
    -webkit-text-fill-color: #78877F !important;
    opacity: 1 !important;
}

/* Selectbox */

div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background: #FFFFFF !important;
    border: 1px solid #CBD5D1 !important;
    border-radius: 8px !important;
    color: #263B35 !important;
}

div[data-testid="stSelectbox"] div[data-baseweb="select"] span {
    color: #263B35 !important;
    -webkit-text-fill-color: #263B35 !important;
}

div[data-testid="stSelectbox"] div[data-baseweb="select"] svg {
    color: #123B35 !important;
    fill: #123B35 !important;
}

div[data-baseweb="popover"] {
    background: #FFFFFF !important;
}

div[data-baseweb="popover"] ul,
div[data-baseweb="popover"] li {
    background: #FFFFFF !important;
    color: #263B35 !important;
}

div[data-baseweb="popover"] li span {
    color: #263B35 !important;
}

div[data-baseweb="popover"] li:hover {
    background: #EAF1ED !important;
}

/* ==========================================
   FORM SUBMIT
========================================== */

div[data-testid="stFormSubmitButton"] button {
    background: var(--green) !important;
    color: var(--white) !important;
    -webkit-text-fill-color: var(--white) !important;
    border: 1px solid var(--green) !important;
    border-radius: 9px !important;
    min-height: 48px !important;
    font-weight: 700 !important;
}

div[data-testid="stFormSubmitButton"] button p,
div[data-testid="stFormSubmitButton"] button span {
    color: var(--white) !important;
    -webkit-text-fill-color: var(--white) !important;
}

div[data-testid="stFormSubmitButton"] button:hover {
    background: var(--gold) !important;
    border-color: var(--gold) !important;
}

/* ==========================================
   TITLES
========================================== */

.section-title {
    font-family: 'Playfair Display', serif;
    font-size: 30px;
    color: var(--dark-green) !important;
    margin-top: 25px;
}

.section-subtitle {
    color: var(--muted) !important;
    font-size: 14px;
    margin-bottom: 20px;
}

/* ==========================================
   HERO
========================================== */

.hero {
    background: linear-gradient(110deg, #0C2F2B, #185348);
    padding: 65px 45px;
    border-radius: 20px;
    color: var(--white);
    margin: 20px 0 35px;
}

.hero h1 {
    font-family: 'Playfair Display', serif;
    font-size: 46px;
    color: var(--white) !important;
}

.hero p {
    color: #E1EEE9 !important;
    line-height: 1.8;
    max-width: 650px;
}

/* ==========================================
   DESTINATION CARDS
========================================== */

.destination-card {
    background: var(--white);
    border: 1px solid #E8EDF0;
    border-radius: 13px;
    overflow: hidden;
    margin-bottom: 8px;
}

.destination-card img {
    width: 100%;
    height: 165px;
    object-fit: cover;
    display: block;
}

.destination-info {
    padding: 12px;
}

.destination-info h3 {
    color: var(--dark-green) !important;
    font-size: 16px;
    margin: 0;
}

.destination-info p {
    color: var(--muted) !important;
    font-size: 12px;
}

/* ==========================================
   PLANNER IMAGE
========================================== */

.travel-intro {
    min-height: 610px;
    border-radius: 17px;
    overflow: hidden;
    background-image:
        linear-gradient(
            180deg,
            rgba(12,47,43,.15),
            rgba(12,47,43,.96)
        ),
        url("https://images.unsplash.com/photo-1470770841072-f978cf4d019e?auto=format&fit=crop&w=1000&q=85");
    background-size: cover;
    background-position: center;
    padding: 30px;
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
}

.travel-intro h2 {
    font-family: 'Playfair Display', serif;
    font-size: 35px;
    color: var(--white) !important;
}

.travel-intro p,
.travel-intro li {
    color: #E4EEE9 !important;
    font-size: 13px;
    line-height: 1.9;
}

.travel-intro .eyebrow {
    color: #E6BD83 !important;
    letter-spacing: 2px;
    font-size: 11px;
    font-weight: 700;
}

/* ==========================================
   FEATURE CARDS
========================================== */

.feature-box {
    background: var(--white);
    border: 1px solid #E5E9ED;
    border-radius: 12px;
    padding: 20px;
    min-height: 125px;
}

.feature-box h4 {
    color: var(--green) !important;
    font-size: 15px;
}

.feature-box p {
    color: var(--muted) !important;
    font-size: 12px;
    line-height: 1.7;
}

/* ==========================================
   FOOTER
========================================== */

.footer {
    text-align: center;
    color: var(--muted) !important;
    font-size: 12px;
    padding: 25px 0;
    margin-top: 40px;
    border-top: 1px solid #E5E9ED;
}

/* ==========================================
   TABLES
========================================== */

.stDataFrame {
    width: 100%;
}

div[data-testid="stMarkdownContainer"] table {
    width: 100%;
    border-collapse: collapse;
}

div[data-testid="stMarkdownContainer"] th {
    background: var(--green) !important;
    color: var(--white) !important;
}

div[data-testid="stMarkdownContainer"] td {
    color: var(--text) !important;
}

/* ==========================================
   MOBILE RESPONSIVE DESIGN
========================================== */

@media screen and (max-width: 768px) {

    .block-container {
        padding: 0.7rem 0.85rem 1.5rem !important;
        max-width: 100% !important;
    }

    /* Header */

    .brand-name {
        font-size: 27px !important;
        line-height: 1.2 !important;
    }

    .brand-tagline {
        font-size: 10px !important;
    }

    /* Hero */

    .hero {
        padding: 30px 20px !important;
        margin: 12px 0 22px !important;
        border-radius: 15px !important;
    }

    .hero h1 {
        font-size: 29px !important;
        line-height: 1.3 !important;
    }

    .hero p {
        font-size: 13px !important;
        line-height: 1.7 !important;
    }

    /* Section headings */

    .section-title {
        font-size: 25px !important;
        line-height: 1.35 !important;
        margin-top: 12px !important;
        margin-bottom: 5px !important;
    }

    .section-subtitle {
        font-size: 13px !important;
        line-height: 1.6 !important;
        margin-bottom: 14px !important;
    }

    h1 {
        font-size: 27px !important;
    }

    h2 {
        font-size: 23px !important;
    }

    h3 {
        font-size: 19px !important;
    }

    /* Forms */

    div[data-testid="stForm"] {
        padding: 15px 12px !important;
        border-radius: 12px !important;
        width: 100% !important;
    }

    div[data-testid="stWidgetLabel"],
    div[data-testid="stWidgetLabel"] *,
    div[data-testid="stForm"] label,
    div[data-testid="stForm"] label p {
        color: #123B35 !important;
        opacity: 1 !important;
        visibility: visible !important;
        font-size: 13px !important;
        font-weight: 700 !important;
    }

    /* Search widget */

    .st-key-destination_search label,
    .st-key-destination_search label p,
    .st-key-destination_search [data-testid="stWidgetLabel"] {
        color: #123B35 !important;
        -webkit-text-fill-color: #123B35 !important;
        opacity: 1 !important;
        visibility: visible !important;
        font-size: 14px !important;
    }

    .st-key-destination_search input {
        min-height: 45px !important;
        font-size: 14px !important;
        background: #FFFFFF !important;
        color: #123B35 !important;
        -webkit-text-fill-color: #123B35 !important;
    }

    /* All inputs */

    div[data-testid="stTextInput"] [data-baseweb="input"],
    div[data-testid="stNumberInput"] [data-baseweb="input"],
    div[data-testid="stDateInput"] [data-baseweb="input"],
    div[data-testid="stTextArea"] [data-baseweb="textarea"] {
        background: #FFFFFF !important;
        border: 1px solid #CBD5D1 !important;
    }

    div[data-testid="stTextInput"] input,
    div[data-testid="stNumberInput"] input,
    div[data-testid="stDateInput"] input,
    div[data-testid="stTextArea"] textarea {
        background: #FFFFFF !important;
        color: #263B35 !important;
        -webkit-text-fill-color: #263B35 !important;
        min-height: 43px !important;
        font-size: 14px !important;
    }

    div[data-testid="stTextInput"] input::placeholder,
    div[data-testid="stTextArea"] textarea::placeholder {
        color: #78877F !important;
        -webkit-text-fill-color: #78877F !important;
        opacity: 1 !important;
    }

    /* Buttons */

    div.stButton > button,
    div.stDownloadButton > button,
    div[data-testid="stFormSubmitButton"] button {
        width: 100% !important;
        min-height: 45px !important;
        font-size: 14px !important;
    }

    /* Planner image */

    .travel-intro {
        min-height: 350px !important;
        padding: 22px !important;
        margin-bottom: 12px !important;
    }

    .travel-intro h2 {
        font-size: 27px !important;
    }

    .travel-intro p,
    .travel-intro li {
        font-size: 13px !important;
    }

    /* Destination cards */

    .destination-card {
        border-radius: 12px !important;
        margin-bottom: 5px !important;
    }

    .destination-card img {
        height: 150px !important;
        width: 100% !important;
        object-fit: cover !important;
    }

    .destination-info {
        padding: 10px !important;
    }

    /* Feature cards */

    .feature-box {
        min-height: auto !important;
        padding: 15px !important;
        margin-bottom: 5px !important;
    }

    /* Tables */

    div[data-testid="stMarkdownContainer"] {
        overflow-wrap: anywhere;
    }

    div[data-testid="stMarkdownContainer"] table {
        font-size: 12px !important;
        display: block;
        overflow-x: auto;
        width: 100% !important;
    }

    /* Footer */

    .footer {
        padding: 18px 8px !important;
        margin-top: 22px !important;
        font-size: 11px !important;
    }
}

@media screen and (max-width: 400px) {

    .block-container {
        padding-left: 10px !important;
        padding-right: 10px !important;
    }

    .brand-name {
        font-size: 23px !important;
    }

    .hero {
        padding: 25px 16px !important;
    }

    .hero h1 {
        font-size: 25px !important;
    }

    .section-title {
        font-size: 22px !important;
    }

    div[data-testid="stForm"] {
        padding: 12px 10px !important;
    }

    .destination-card img {
        height: 135px !important;
    }
}

</style>
""")


# ==========================================
# HEADER
# ==========================================

def show_header():

    col1, col2 = st.columns([3, 1])

    with col1:

        logo_col, text_col = st.columns([1, 4])

        with logo_col:
            if os.path.exists("logo.webp"):
                st.image("logo.webp", width=75)
            else:
                st.warning("Please add logo.webp beside app.py")

        with text_col:

            st.markdown(
                '<div class="brand-name">MUSAFIRLY</div>',
                unsafe_allow_html=True
            )

            st.markdown(
                '<div class="brand-tagline">'
                'Discover More. Travel Better.'
                '</div>',
                unsafe_allow_html=True
            )

    with col2:

        if st.button(
            "Plan Your Trip",
            key="header_plan_trip",
            use_container_width=True
        ):
            st.session_state.history = ["home"]
            st.session_state.page = "explore"
            st.rerun()


def show_back_button():

    if st.session_state.page != "home":

        if st.button("← Back", key=f"back_{st.session_state.page}"):
            go_back()


# ==========================================
# DESTINATION SELECTION
# ==========================================

def select_destination(city):

    st.session_state.selected_destination = city
    navigate("planner")


# ==========================================
# DESTINATION CARDS
# ==========================================

def show_destination_cards(destinations):

    for row in range(0, len(destinations), 4):

        columns = st.columns(4)

        for i, col in enumerate(columns):

            index = row + i

            if index >= len(destinations):
                break

            city, country, image = destinations[index]

            with col:

                image_url = (
                    f"https://images.unsplash.com/{image}"
                    "?auto=format&fit=crop&w=700&q=80"
                )

                st.html(f"""
                <div class="destination-card">
                    <img src="{image_url}" alt="{escape(city)}">
                    <div class="destination-info">
                        <h3>{escape(city)}</h3>
                        <p>{escape(country)}</p>
                    </div>
                </div>
                """)

                if st.button(
                    "Select",
                    key=f"select_{city}",
                    use_container_width=True
                ):
                    select_destination(f"{city}, {country}")


# ==========================================
# HOME PAGE
# ==========================================

def show_home():

    st.html("""
    <div class="hero">
        <div style="color:#d49a55;letter-spacing:2px;font-size:12px;">
            YOUR PERSONAL TRAVEL COMPANION
        </div>

        <h1>
            Explore the World.<br>
            One Journey at a Time.
        </h1>

        <p>
            Plan unforgettable journeys with your personal AI travel
            assistant. Discover destinations, explore attractions,
            manage your budget and create your perfect itinerary.
        </p>
    </div>
    """)

    st.html("""
    <div class="section-title">Popular Destinations</div>
    <div class="section-subtitle">
        Discover beautiful places around the world.
    </div>
    """)

    show_destination_cards(POPULAR_DESTINATIONS)

    st.markdown("---")

    if st.button(
        "Explore All Destinations",
        use_container_width=True
    ):
        navigate("explore")

    st.html("""
    <div class="section-title">
        Why Plan Your Journey With Musafirly?
    </div>
    """)

    c1, c2, c3 = st.columns(3)

    with c1:
        st.html("""
        <div class="feature-box">
            <h4>Smart Trip Planning</h4>
            <p>Create personalized travel itineraries.</p>
        </div>
        """)

    with c2:
        st.html("""
        <div class="feature-box">
            <h4>Budget Management</h4>
            <p>Organize your journey around your budget.</p>
        </div>
        """)

    with c3:
        st.html("""
        <div class="feature-box">
            <h4>Personalized Experiences</h4>
            <p>Discover attractions and local activities.</p>
        </div>
        """)


# ==========================================
# EXPLORE DESTINATIONS
# ==========================================

def show_explore_page():

    show_back_button()

    st.html("""
    <div class="section-title">
        Explore All Destinations
    </div>

    <div class="section-subtitle">
        Find your next adventure anywhere in the world.
    </div>
    """)

    # Keep the native Streamlit label visible.
    # The CSS targets this widget using its unique key.

    search = st.text_input(
        "Search Your Destination",
        placeholder="Enter a city or country...",
        key="destination_search",
        label_visibility="visible"
    )

    if st.button(
        "Plan This Destination",
        key="plan_destination",
        use_container_width=True
    ):

        if search.strip():
            select_destination(search.strip())
        else:
            st.warning("Please enter a destination.")

    st.markdown("### Popular Destinations")

    destinations = POPULAR_DESTINATIONS

    if search.strip():

        destinations = [
            item for item in POPULAR_DESTINATIONS
            if search.lower() in (
                item[0] + " " + item[1]
            ).lower()
        ]

        if not destinations:
            st.info(
                "No matching popular destination. "
                "You can still plan your trip using the "
                "destination entered above."
            )

    if destinations:
        show_destination_cards(destinations)


# ==========================================
# AI JOURNEY GENERATION
# ==========================================

def generate_journey(
    departure,
    destination,
    days,
    budget,
    travelers,
    travel_style,
    start_date,
    preferences
):

    if not GROQ_API_KEY:
        st.error("Groq API key is missing.")
        return None

    client = Groq(api_key=GROQ_API_KEY)

    prompt = f"""
You are Musafirly, a professional AI travel assistant.

Create a detailed and practical travel itinerary.

Departure: {departure}
Destination: {destination}
Duration: {days} days
Budget: {budget}
Travelers: {travelers}
Travel style: {travel_style}
Start date: {start_date}
Additional preferences: {preferences}

Include:

1. Destination introduction.
2. Travel route from departure location.
3. Transportation suggestions.
4. Day-by-day itinerary.
5. Morning, afternoon and evening activities.
6. Tourist attractions.
7. Local food recommendations.
8. Accommodation suggestions.
9. Estimated transportation expenses.
10. Estimated food expenses.
11. Estimated accommodation expenses.
12. Estimated activity expenses.
13. Total estimated budget.
14. Useful travel tips.
15. Packing suggestions.
16. Travel documents and entry considerations.

Important:
- Support any destination worldwide.
- Do not invent confirmed bookings or flight schedules.
- Clearly label all prices as estimates.
- Mention relevant currencies.
- Make the plan practical and personalized.
- Use clear Markdown headings and properly formatted tables.
- Clearly identify travel advisories and serious safety concerns.
- Do not present unverified prices, transport routes or entry requirements as confirmed facts.
"""

    try:

        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "system",
                    "content": "You are Musafirly, a professional AI travel assistant."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.6,
            max_completion_tokens=5000
        )

        return response.choices[0].message.content

    except Exception as e:

        st.error(f"Unable to generate journey: {str(e)}")
        return None


# ==========================================
# TRIP PLANNER
# ==========================================

def show_planner():

    show_back_button()

    st.html("""
    <div class="section-title">
        Plan Your Smart Journey
    </div>

    <div class="section-subtitle">
        Your next adventure is just a few details away.
    </div>
    """)

    left, right = st.columns([0.85, 1.15], gap="large")

    with left:

        st.html("""
        <div class="travel-intro">

            <div class="eyebrow">
                DISCOVER. EXPLORE. EXPERIENCE.
            </div>

            <h2>
                Your Next Adventure Starts Here.
            </h2>

            <p>
                Every great journey begins with a plan.
                Let Musafirly help you discover new places
                and create a travel experience that matches
                your interests, time and budget.
            </p>

            <ul>
                <li>Personalized travel itineraries</li>
                <li>Estimated trip budget</li>
                <li>Attractions and local experiences</li>
            </ul>

        </div>
        """)

    with right:

        st.markdown("### Your Journey")

        with st.form("travel_form"):

            departure = st.text_input(
                "Where are you travelling from?",
                placeholder="e.g. Faisalabad, Pakistan"
            )

            destination = st.text_input(
                "Where do you want to go?",
                value=st.session_state.selected_destination,
                placeholder="e.g. Paris, France"
            )

            st.markdown("### Travel Details")

            c1, c2 = st.columns(2)

            with c1:

                start_date = st.date_input(
                    "Travel start date",
                    value=date.today() + timedelta(days=7),
                    min_value=date.today()
                )

                days = st.number_input(
                    "Number of days",
                    min_value=1,
                    max_value=60,
                    value=5
                )

                travelers = st.number_input(
                    "Number of travelers",
                    min_value=1,
                    max_value=30,
                    value=2
                )

            with c2:

                budget = st.selectbox(
                    "Your total budget",
                    [
                        "Budget friendly",
                        "Moderate",
                        "Luxury",
                        "Flexible budget"
                    ]
                )

                travel_style = st.selectbox(
                    "Travel style",
                    [
                        "Adventure",
                        "Relaxation",
                        "Family vacation",
                        "Romantic getaway",
                        "Cultural exploration",
                        "Shopping",
                        "Nature and sightseeing",
                        "Mixed experiences"
                    ]
                )

            preferences = st.text_area(
                "Additional preferences",
                placeholder="Tell us about your interests, food preferences or activities...",
                height=100
            )

            submitted = st.form_submit_button(
                "Generate My Smart Journey",
                use_container_width=True
            )

        if submitted:

            if not departure.strip():
                st.warning("Please enter your departure location.")

            elif not destination.strip():
                st.warning("Please enter your destination.")

            else:

                with st.spinner(
                    "Musafirly is creating your personalized journey..."
                ):

                    result = generate_journey(
                        departure.strip(),
                        destination.strip(),
                        days,
                        budget,
                        travelers,
                        travel_style,
                        start_date,
                        preferences
                    )

                if result:

                    st.session_state.travel_result = result

                    st.session_state.trip_data = {
                        "departure": departure.strip(),
                        "destination": destination.strip(),
                        "days": days,
                        "budget": budget,
                        "travelers": travelers,
                        "start_date": str(start_date),
                        "travel_style": travel_style,
                        "preferences": preferences
                    }

                    navigate("result")

    st.markdown("---")

    st.markdown(
        "<h3 style='text-align:center;color:#174e43;'>"
        "Everything You Need for a Better Journey"
        "</h3>",
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.html("""
        <div class="feature-box">
            <h4>Smart Itinerary</h4>
            <p>Get a day-by-day travel plan.</p>
        </div>
        """)

    with c2:
        st.html("""
        <div class="feature-box">
            <h4>Budget Planning</h4>
            <p>Understand your estimated travel expenses.</p>
        </div>
        """)

    with c3:
        st.html("""
        <div class="feature-box">
            <h4>Travel Experiences</h4>
            <p>Discover attractions and activities.</p>
        </div>
        """)


# ==========================================
# PROFESSIONAL PDF GENERATION
# ==========================================

def generate_pdf(content, departure, destination):

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=42,
        leftMargin=42,
        topMargin=45,
        bottomMargin=45
    )

    green = colors.HexColor("#174E43")
    gold = colors.HexColor("#D49A55")
    light = colors.HexColor("#F2F6F4")

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="Brand",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=25,
        textColor=green,
        alignment=TA_CENTER,
        spaceAfter=5
    ))

    styles.add(ParagraphStyle(
        name="Subtitle",
        parent=styles["Normal"],
        fontSize=11,
        textColor=colors.HexColor("#64748B"),
        alignment=TA_CENTER,
        spaceAfter=20
    ))

    styles.add(ParagraphStyle(
        name="Section",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=14,
        textColor=green,
        spaceBefore=16,
        spaceAfter=9,
        keepWithNext=True
    ))

    styles.add(ParagraphStyle(
        name="Subheading",
        parent=styles["Heading3"],
        fontSize=11,
        textColor=green,
        spaceBefore=9,
        spaceAfter=5,
        keepWithNext=True
    ))

    styles.add(ParagraphStyle(
        name="BodyCustom",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
        textColor=colors.HexColor("#333333"),
        spaceAfter=7
    ))

    styles.add(ParagraphStyle(
        name="BulletCustom",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
        leftIndent=15,
        firstLineIndent=-9,
        spaceAfter=5
    ))

    styles.add(ParagraphStyle(
        name="TableCustom",
        parent=styles["BodyText"],
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor("#333333")
    ))

    def clean_text(text):

        replacements = {
            "\u25a0": "-",
            "\u2011": "-",
            "\u2013": "-",
            "\u2014": "-",
            "\u2192": " to ",
            "\u2194": " to ",
            "\u2248": "approximately ",
            "\u00b0": " degrees ",
            "\u2022": "-",
            "\u00a0": " "
        }

        for old, new in replacements.items():
            text = text.replace(old, new)

        return text

    def format_inline(text):

        text = escape(clean_text(text))

        text = re.sub(
            r'\*\*(.*?)\*\*',
            r'<b>\1</b>',
            text
        )

        text = re.sub(
            r'(?<!\*)\*([^*]+)\*(?!\*)',
            r'<i>\1</i>',
            text
        )

        text = re.sub(
            r'`(.*?)`',
            r'<font name="Courier">\1</font>',
            text
        )

        return text

    story = []

    story.append(Paragraph("MUSAFIRLY", styles["Brand"]))

    story.append(Paragraph(
        "Discover More. Travel Better.",
        styles["Subtitle"]
    ))

    story.append(HRFlowable(
        width="100%",
        thickness=1.5,
        color=gold,
        spaceAfter=18
    ))

    story.append(Paragraph(
        "Travel Plan",
        styles["Section"]
    ))

    story.append(Paragraph(
        f"<b>From:</b> {escape(clean_text(departure))}<br/>"
        f"<b>Destination:</b> {escape(clean_text(destination))}",
        styles["BodyCustom"]
    ))

    story.append(Spacer(1, 12))

    lines = content.splitlines()

    if lines and "travel itinerary" in lines[0].lower():
        lines = lines[1:]

    def is_table_line(line):

        return (
            "|" in line and
            line.strip().startswith("|")
        )

    def parse_table(table_lines):

        data = []

        for line in table_lines:

            cells = [
                cell.strip()
                for cell in line.strip().strip("|").split("|")
            ]

            if all(
                re.fullmatch(r'[-:\s]+', cell or "-")
                for cell in cells
            ):
                continue

            data.append([
                Paragraph(
                    format_inline(cell),
                    styles["TableCustom"]
                )
                for cell in cells
            ])

        if not data:
            return

        columns = max(len(row) for row in data)

        for row in data:
            while len(row) < columns:
                row.append(
                    Paragraph("", styles["TableCustom"])
                )

        available_width = A4[0] - 84

        table = Table(
            data,
            colWidths=[available_width / columns] * columns,
            repeatRows=1,
            hAlign="LEFT"
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), green),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("BACKGROUND", (0, 1), (-1, -1), light),
            ("GRID", (0, 0), (-1, -1), 0.4,
             colors.HexColor("#DCE5E1")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
        ]))

        story.append(table)
        story.append(Spacer(1, 10))

    i = 0

    while i < len(lines):

        line = lines[i].strip()

        if not line:
            i += 1
            continue

        if is_table_line(line):

            table_lines = []

            while i < len(lines) and is_table_line(
                lines[i].strip()
            ):
                table_lines.append(lines[i].strip())
                i += 1

            parse_table(table_lines)
            continue

        if line in ("---", "***", "___"):

            story.append(HRFlowable(
                width="100%",
                thickness=0.5,
                color=colors.HexColor("#DCE5E1"),
                spaceBefore=7,
                spaceAfter=7
            ))

            i += 1
            continue

        heading_match = re.match(
            r'^(#{1,3})\s*(.*)',
            line
        )

        bold_heading = re.match(
            r'^\*\*(\d+\.\s+.*?)\*\*$',
            line
        )

        if heading_match:

            level = len(heading_match.group(1))
            heading = heading_match.group(2)

            style = (
                styles["Section"]
                if level <= 2
                else styles["Subheading"]
            )

            story.append(Paragraph(
                format_inline(heading),
                style
            ))

            i += 1
            continue

        if bold_heading:

            story.append(Paragraph(
                format_inline(bold_heading.group(1)),
                styles["Section"]
            ))

            i += 1
            continue

        if line.startswith(">"):

            quote = line.lstrip(">").strip()

            story.append(Paragraph(
                "<i>" + format_inline(quote) + "</i>",
                styles["BodyCustom"]
            ))

            i += 1
            continue

        if line.startswith(("- ", "* ")):

            bullet = line[2:].strip()

            story.append(Paragraph(
                "&bull; " + format_inline(bullet),
                styles["BulletCustom"]
            ))

            i += 1
            continue

        number_match = re.match(r'^(\d+)\.\s+(.*)', line)

        if number_match:

            number = number_match.group(1)
            text = number_match.group(2)

            story.append(Paragraph(
                f"<b>{number}.</b> " + format_inline(text),
                styles["BulletCustom"]
            ))

            i += 1
            continue

        story.append(Paragraph(
            format_inline(line),
            styles["BodyCustom"]
        ))

        i += 1

    story.append(Spacer(1, 20))

    story.append(HRFlowable(
        width="100%",
        thickness=1,
        color=gold
    ))

    story.append(Spacer(1, 10))

    story.append(Paragraph(
        "Created with <b>MUSAFIRLY</b> - Discover More. Travel Better.",
        ParagraphStyle(
            "FooterCustom",
            parent=styles["Normal"],
            fontSize=8,
            textColor=green,
            alignment=TA_CENTER
        )
    ))

    def add_page_number(canvas, document):

        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))

        canvas.drawCentredString(
            A4[0] / 2,
            25,
            f"Page {document.page}"
        )

        canvas.restoreState()

    doc.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    buffer.seek(0)

    return buffer.getvalue()


# ==========================================
# RESULT PAGE
# ==========================================

def show_result():

    show_back_button()

    trip = st.session_state.trip_data

    departure = trip.get("departure", "")
    destination = trip.get("destination", "")
    result = st.session_state.travel_result

    st.html("""
    <div class="section-title">
        Your Personalized Travel Plan
    </div>

    <div class="section-subtitle">
        Your journey is ready. Explore your personalized itinerary.
    </div>
    """)

    st.markdown(f"### {escape(departure)} to {escape(destination)}")

    st.markdown(result)

    st.markdown("---")

    pdf_file = generate_pdf(
        result,
        departure,
        destination
    )

    filename = (
        destination.lower()
        .replace(" ", "_")
        .replace("/", "_")
        + "_travel_plan.pdf"
    )

    st.download_button(
        "Download Travel Plan as PDF",
        data=pdf_file,
        file_name=filename,
        mime="application/pdf",
        use_container_width=True
    )

    if st.button(
        "Plan Another Trip",
        use_container_width=True
    ):

        st.session_state.selected_destination = ""
        st.session_state.travel_result = ""
        st.session_state.trip_data = {}
        st.session_state.history = ["home"]
        st.session_state.page = "explore"

        st.rerun()


# ==========================================
# FOOTER
# ==========================================

def show_footer():

    st.html("""
    <div class="footer">
        <strong>MUSAFIRLY</strong><br>
        Discover More. Travel Better.<br><br>
        Your journey, intelligently planned.
    </div>
    """)


# ==========================================
# MAIN APPLICATION
# ==========================================

show_header()

st.markdown("---")

if st.session_state.page == "home":

    show_home()

elif st.session_state.page == "explore":

    show_explore_page()

elif st.session_state.page == "planner":

    show_planner()

elif st.session_state.page == "result":

    show_result()

show_footer()
