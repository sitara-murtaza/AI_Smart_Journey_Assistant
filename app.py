import os
import re
import streamlit as st
from groq import Groq
from dotenv import load_dotenv
from datetime import date, timedelta

load_dotenv()

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Journey Studio | AI Travel Planner",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

GROQ_MODEL = "openai/gpt-oss-20b"

# =====================================================
# 2. API CONFIGURATION
# =====================================================

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except (KeyError, FileNotFoundError):
        api_key = None

# =====================================================
# 3. CUSTOM CSS
# =====================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@500;600;700&display=swap');

:root {
    --forest: #173F35;
    --deep: #091B16;
    --panel: rgba(12, 34, 27, 0.91);
    --panel-soft: rgba(18, 48, 38, 0.88);
    --accent: #A8D5B5;
    --text: #F4F7F3;
    --muted: #B7C7BE;
    --border: rgba(214, 235, 220, 0.20);
}

/* Full page scenic background */

html, body, .stApp {
    font-family: 'DM Sans', sans-serif;
    color: var(--text);
    background: #091B16;
}

.stApp {
    background:
        linear-gradient(
            115deg,
            rgba(4, 20, 15, .94) 0%,
            rgba(7, 29, 22, .83) 48%,
            rgba(7, 24, 19, .72) 100%
        ),
        url("https://images.unsplash.com/photo-1470770841072-f978cf4d019e?auto=format&fit=crop&w=2400&q=90")
        center center / cover fixed;
    background-attachment: fixed;
}

[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"] {
    background: transparent !important;
}

.block-container {
    max-width: 1180px;
    padding-top: 1.2rem;
    padding-bottom: 3rem;
}

#MainMenu, footer {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: rgba(5, 20, 15, .20);
}

/* Navigation */

.navbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 13px 2px 20px;
    margin-bottom: 28px;
    border-bottom: 1px solid var(--border);
}

.brand {
    color: #FFFFFF;
    font-size: 19px;
    font-weight: 800;
    letter-spacing: .7px;
}

.nav-right {
    color: #D2E2D7;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.7px;
    text-transform: uppercase;
}

/* Hero section */

.hero {
    position: relative;
    overflow: hidden;
    min-height: 350px;
    padding: 54px 58px;
    margin-bottom: 38px;
    border: 1px solid rgba(255,255,255,.20);
    border-radius: 22px;

    background:
        linear-gradient(
            90deg,
            rgba(5, 25, 18, .91) 0%,
            rgba(8, 35, 25, .62) 55%,
            rgba(8, 35, 25, .10) 100%
        ),
        url("https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=2000&q=90")
        center 48% / cover;

    box-shadow: 0 22px 60px rgba(0,0,0,.28);

    display: flex;
    flex-direction: column;
    justify-content: center;
}

.hero-label {
    color: #C5E5CE;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2.5px;
    text-transform: uppercase;
}

.hero h1 {
    color: #FFFFFF !important;
    font-family: 'Playfair Display', serif;
    font-size: clamp(38px, 5vw, 59px);
    line-height: 1.12;
    max-width: 650px;
    margin: 17px 0 13px;
}

.hero p {
    color: #E1ECE5 !important;
    font-size: 15px;
    line-height: 1.8;
    max-width: 510px;
    margin: 0;
}

/* Section headings */

.section-title {
    color: #FFFFFF;
    font-family: 'Playfair Display', serif;
    font-size: 30px;
    font-weight: 600;
    margin-bottom: 5px;
}

.section-description {
    color: #C1D0C7;
    font-size: 13px;
    margin-bottom: 22px;
}

.subheading {
    color: #D6EBDD;
    font-size: 15px;
    font-weight: 700;
    margin: 5px 0 15px;
}

/* Form and cards */

[data-testid="stForm"],
[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--panel) !important;
    border: 1px solid var(--border) !important;
    border-radius: 16px !important;
    box-shadow: 0 14px 38px rgba(0,0,0,.18);
}

[data-testid="stForm"] {
    padding: 24px 25px 18px !important;
}

[data-testid="stVerticalBlockBorderWrapper"] > div {
    background: transparent !important;
}

[data-testid="stHorizontalBlock"] {
    gap: 1rem;
}

/* Inputs */

.stTextInput label,
.stTextArea label,
.stNumberInput label,
.stDateInput label,
.stSelectbox label,
.stMultiSelect label,
.stSlider label {
    color: #DCE9E0 !important;
    font-size: 12px !important;
    font-weight: 600 !important;
}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    background: rgba(245,249,246,.97) !important;
    color: #19372B !important;
    border: 1px solid rgba(190,215,198,.55) !important;
    border-radius: 9px !important;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #718278 !important;
}

div[data-baseweb="select"] > div {
    background: rgba(245,249,246,.97) !important;
    border-color: rgba(190,215,198,.55) !important;
    border-radius: 9px !important;
    color: #19372B !important;
}

div[data-baseweb="select"] span {
    color: #19372B !important;
}

.stMultiSelect [data-baseweb="tag"] {
    background: #DCEBDD !important;
}

.stMultiSelect [data-baseweb="tag"] span {
    color: #173F35 !important;
}

/* Buttons */

.stButton > button,
.stFormSubmitButton > button {
    background: #2F7656 !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(210,239,219,.25) !important;
    border-radius: 10px !important;
    min-height: 48px;
    font-weight: 700 !important;
    transition: .2s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #3B8A65 !important;
    transform: translateY(-1px);
    color: #FFFFFF !important;
}

/* Generated itinerary */

[data-testid="stMarkdownContainer"] {
    color: #EAF1EC;
}

[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3 {
    color: #FFFFFF !important;
    font-family: 'Playfair Display', serif;
}

[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li {
    color: #E0EAE3;
    line-height: 1.8;
}

[data-testid="stMarkdownContainer"] table {
    width: 100%;
    background: rgba(7,25,18,.72);
    border-collapse: collapse;
}

[data-testid="stMarkdownContainer"] th {
    background: #245B43;
    color: #FFFFFF;
    padding: 12px;
}

[data-testid="stMarkdownContainer"] td {
    color: #E6EFE9;
    padding: 12px;
    border-bottom: 1px solid var(--border);
}

/* Budget cards */

[data-testid="stMetric"] {
    background: rgba(25, 67, 49, .56);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 13px;
}

[data-testid="stMetricLabel"] {
    color: #C7D8CD !important;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
}

/* Download button */

.stDownloadButton > button {
    background: transparent !important;
    color: #E6F2E9 !important;
    border: 1px solid #9CC7A8 !important;
    border-radius: 9px !important;
    font-weight: 700 !important;
    min-height: 45px;
}

hr {
    border-color: var(--border) !important;
}

.stCaption,
[data-testid="stCaptionContainer"] {
    color: #BDCEC3 !important;
}

/* Footer */

.footer {
    text-align: center;
    color: #B8C9BE;
    font-size: 11px;
    letter-spacing: .5px;
    padding: 28px 0 8px;
}

/* Responsive */

@media (max-width: 700px) {

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .hero {
        padding: 32px 25px;
        min-height: 300px;
    }

    .hero h1 {
        font-size: 38px;
    }

    .navbar {
        gap: 10px;
    }

    .brand {
        font-size: 15px;
    }

    .nav-right {
        font-size: 8px;
        letter-spacing: 1px;
    }

    [data-testid="stForm"] {
        padding: 17px 14px !important;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 4. NAVIGATION AND HERO
# =====================================================

st.markdown("""
<div class="navbar">
    <div class="brand">JOURNEY STUDIO</div>
    <div class="nav-right">
        Explore &nbsp;·&nbsp; Plan &nbsp;·&nbsp; Discover
    </div>
</div>

<section class="hero">

    <div class="hero-label">
        Your next adventure begins here
    </div>

    <h1>
        Discover somewhere<br>
        extraordinary.
    </h1>

    <p>
        Thoughtfully designed travel plans, meaningful experiences
        and smarter budget planning, all in one place.
    </p>

</section>
""", unsafe_allow_html=True)


# =====================================================
# 5. TRAVEL PLANNING FORM
# =====================================================

st.markdown("""
<div class="section-title">Plan your journey</div>

<div class="section-description">
Tell us where you want to go. We will help shape the journey around you.
</div>
""", unsafe_allow_html=True)


with st.form("journey_form"):

    st.markdown(
        '<div class="subheading">01 &nbsp; Destination details</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:

        origin = st.text_input(
            "Starting location",
            placeholder="e.g. Faisalabad, Pakistan"
        )

        destination = st.text_input(
            "Destination",
            placeholder="e.g. Hunza, Pakistan"
        )

    with col2:

        start_date = st.date_input(
            "Travel start date",
            value=date.today(),
            min_value=date.today()
        )

        duration = st.slider(
            "Trip duration",
            min_value=1,
            max_value=30,
            value=5,
            format="%d days"
        )

    st.divider()

    st.markdown(
        '<div class="subheading">02 &nbsp; Budget and travelers</div>',
        unsafe_allow_html=True
    )

    col3, col4, col5 = st.columns(3)

    with col3:

        budget = st.number_input(
            "Total estimated budget",
            min_value=0,
            value=50000,
            step=5000
        )

    with col4:

        currency = st.selectbox(
            "Currency",
            ["PKR", "USD", "EUR", "GBP", "AED"]
        )

    with col5:

        travelers = st.number_input(
            "Number of travelers",
            min_value=1,
            max_value=20,
            value=2
        )

    st.divider()

    st.markdown(
        '<div class="subheading">03 &nbsp; Travel preferences</div>',
        unsafe_allow_html=True
    )

    col6, col7 = st.columns(2)

    with col6:

        travel_style = st.selectbox(
            "Travel style",
            [
                "Budget Friendly",
                "Adventure",
                "Luxury",
                "Family Friendly",
                "Relaxing",
                "Cultural Exploration"
            ]
        )

    with col7:

        interests = st.multiselect(
            "Your interests",
            [
                "Nature",
                "Mountains",
                "Historical Places",
                "Food",
                "Shopping",
                "Beaches",
                "Adventure",
                "Photography",
                "Museums",
                "Local Culture"
            ],
            default=["Nature", "Photography"]
        )

    additional_notes = st.text_area(
        "Anything else we should know?",
        placeholder=(
            "Mention special requirements, preferred experiences "
            "or places you want to include."
        ),
        height=95
    )

    st.write("")

    submit = st.form_submit_button(
        "Create my travel itinerary",
        use_container_width=True
    )


# =====================================================
# 6. GENERATED TEXT CLEANER
# =====================================================

def clean_generated_text(text):

    emoji_pattern = re.compile(
        "["
        "\U0001F000-\U0001FAFF"
        "\U00002600-\U000027BF"
        "\U0000FE00-\U0000FE0F"
        "\U0000200D"
        "\U0001F1E6-\U0001F1FF"
        "]+",
        flags=re.UNICODE
    )

    text = emoji_pattern.sub("", text)

    cleaned_lines = []

    for line in text.splitlines():

        line = re.sub(r"^\s*[-•]\s+", "", line)
        line = re.sub(r"[-‐‑‒–—]", " ", line)

        cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


# =====================================================
# 7. AI ITINERARY GENERATION
# =====================================================

def generate_journey(
    origin,
    destination,
    start_date,
    duration,
    budget,
    currency,
    travelers,
    travel_style,
    interests,
    additional_notes
):

    client = Groq(api_key=api_key)

    end_date = start_date + timedelta(days=duration - 1)

    prompt = f"""
You are a professional travel planning consultant.

Create a detailed, realistic and personalized travel itinerary.

TRAVEL DETAILS

Starting Location: {origin}
Destination: {destination}
Start Date: {start_date}
End Date: {end_date}
Duration: {duration} days
Total Budget: {budget} {currency}
Number of Travelers: {travelers}
Travel Style: {travel_style}
Interests: {", ".join(interests)}
Additional Preferences: {additional_notes}

REQUIRED SECTIONS

1. JOURNEY OVERVIEW

Explain the journey and summarize the travel experience.

2. DAY BY DAY ITINERARY

Create a separate heading for each day.

For every day include suggested places, activities,
approximate time allocation and food recommendations.

3. ESTIMATED BUDGET BREAKDOWN

Include transportation, accommodation, food, activities,
other expenses and estimated total cost.

Explain whether the total fits the user's budget.

4. TRAVEL RECOMMENDATIONS

Include transportation suggestions, things to carry,
local tips and practical safety advice.

5. BUDGET OPTIMIZATION

Suggest practical ways to save money.

CONTENT RULES

Do not use emojis, hyphens or dash style bullets.
Use numbered lists and clear headings.
Use natural, professional and destination specific language.
Avoid generic introductions.
Clearly label all prices as estimates.
Do not invent live hotel prices or booking availability.
Do not claim to have checked real time weather or bookings.
If the budget is insufficient, explain why.
Keep the itinerary detailed but easy to understand.
"""

    response = client.chat.completions.create(

        model=GROQ_MODEL,

        messages=[
            {
                "role": "system",
                "content": (
                    "You are an experienced travel consultant. "
                    "Create personalized, practical and naturally "
                    "written itineraries."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],

        max_tokens=3500,
        temperature=0.6
    )

    return clean_generated_text(
        response.choices[0].message.content
    )


# =====================================================
# 8. GENERATE AND STORE RESULTS
# =====================================================

if "journey_result" not in st.session_state:
    st.session_state.journey_result = None

if "journey_details" not in st.session_state:
    st.session_state.journey_details = None


if submit:

    if not api_key:

        st.error(
            "Groq API key not found. Please configure GROQ_API_KEY."
        )

    elif not origin.strip() or not destination.strip():

        st.warning(
            "Please enter both your starting location and destination."
        )

    elif not interests:

        st.warning(
            "Please select at least one travel interest."
        )

    elif budget <= 0:

        st.warning(
            "Please enter a valid travel budget."
        )

    else:

        with st.spinner("Crafting your personalized journey..."):

            try:

                result = generate_journey(

                    origin=origin,
                    destination=destination,
                    start_date=start_date,
                    duration=duration,
                    budget=budget,
                    currency=currency,
                    travelers=travelers,
                    travel_style=travel_style,
                    interests=interests,
                    additional_notes=additional_notes

                )

                st.session_state.journey_result = result

                st.session_state.journey_details = {
                    "origin": origin,
                    "destination": destination,
                    "start_date": start_date,
                    "duration": duration,
                    "travelers": travelers,
                    "travel_style": travel_style,
                    "budget": budget,
                    "currency": currency
                }

            except Exception as error:

                st.error(
                    f"Unable to generate your itinerary: {error}"
                )


# =====================================================
# 9. DISPLAY RESULTS
# =====================================================

if st.session_state.journey_result:

    details = st.session_state.journey_details

    st.markdown("---")

    st.markdown("""
    <div class="section-title">Your travel itinerary</div>

    <div class="section-description">
    Your journey, thoughtfully organized in one place.
    </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):

        st.markdown(
            f"### {details['origin']} to {details['destination']}"
        )

        st.caption(
            f"{details['start_date']}  |  "
            f"{details['duration']} days  |  "
            f"{details['travelers']} travelers"
        )

        st.divider()

        c1, c2, c3 = st.columns(3)

        with c1:

            st.metric(
                "Total budget",
                f"{details['budget']:,} {details['currency']}"
            )

        with c2:

            st.metric(
                "Trip duration",
                f"{details['duration']} days"
            )

        with c3:

            st.metric(
                "Travel style",
                details["travel_style"]
            )

    with st.container(border=True):

        st.markdown("### Your complete travel plan")

        st.markdown(
            st.session_state.journey_result
        )

    st.download_button(
        label="Download travel itinerary",
        data=st.session_state.journey_result,
        file_name="my_travel_itinerary.md",
        mime="text/markdown",
        use_container_width=True
    )


# =====================================================
# 10. FOOTER
# =====================================================

st.markdown("""
<div class="footer">
    Thoughtful planning for journeys worth remembering.
    <br><br>
    JOURNEY STUDIO
</div>
""", unsafe_allow_html=True)
