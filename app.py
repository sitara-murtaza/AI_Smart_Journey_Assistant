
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

/* Forest green color system */

:root {
    --forest: #173F35;
    --deep: #091B16;
    --green: #2F7656;
    --accent: #A8D5B5;
    --white: #FFFFFF;
    --text: #F4F7F3;
    --muted: #C1D0C7;
    --border: rgba(214,235,220,0.25);

    --primary-color: #2F7656;
}

/* =====================================================
   FULL PAGE BACKGROUND
===================================================== */

html, body, .stApp {
    font-family: 'DM Sans', sans-serif;
    color: var(--text);
    background-color: #091B16;
}

.stApp {
    background-image: url(
        "https://images.unsplash.com/photo-1470770841072-f978cf4d019e?auto=format&fit=crop&w=2400&q=90"
    ) !important;

    background-size: cover !important;
    background-position: center center !important;
    background-repeat: no-repeat !important;
    background-attachment: fixed !important;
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

#MainMenu,
footer {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: transparent !important;
}

/* =====================================================
   NAVIGATION BAR
===================================================== */

.navbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 14px 3px 20px;
    margin-bottom: 28px;
    border-bottom: 1px solid rgba(255,255,255,0.35);
}

.brand {
    color: #FFFFFF;
    font-size: 20px;
    font-weight: 800;
    letter-spacing: 0.8px;
    text-shadow: 0 2px 8px rgba(0,0,0,.4);
}

.nav-right {
    color: #FFFFFF;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.7px;
    text-transform: uppercase;
    text-shadow: 0 2px 8px rgba(0,0,0,.5);
}

/* =====================================================
   HERO IMAGE - NO TEXT, NO GREEN OVERLAY
===================================================== */

.hero {
    width: 100%;
    min-height: 420px;
    border-radius: 22px;
    margin-bottom: 40px;

    background-image: url(
        "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=2000&q=90"
    );

    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;

    box-shadow: 0 20px 55px rgba(0,0,0,0.25);
}

/* =====================================================
   SECTION HEADINGS
===================================================== */

.section-title {
    color: #FFFFFF;
    font-family: 'Playfair Display', serif;
    font-size: 31px;
    font-weight: 600;
    margin-bottom: 6px;
    text-shadow: 0 2px 10px rgba(0,0,0,.65);
}

.section-description {
    color: #FFFFFF;
    font-size: 13px;
    margin-bottom: 23px;
    text-shadow: 0 2px 8px rgba(0,0,0,.7);
}

.subheading {
    color: #E0F1E5;
    font-size: 15px;
    font-weight: 700;
    margin: 5px 0 16px;
}

/* =====================================================
   FORM WITH ITS OWN SCENIC IMAGE
===================================================== */

[data-testid="stForm"] {
    position: relative;
    overflow: hidden;

    background:
        linear-gradient(
            rgba(8,30,22,0.88),
            rgba(8,30,22,0.91)
        ),
        url(
            "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?auto=format&fit=crop&w=1800&q=85"
        );

    background-size: cover !important;
    background-position: center !important;

    border: 1px solid rgba(190,220,195,0.35) !important;
    border-radius: 18px !important;
    padding: 25px !important;

    box-shadow: 0 18px 45px rgba(0,0,0,.28);
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(9,30,22,0.91) !important;
    border: 1px solid var(--border) !important;
    border-radius: 16px !important;
    box-shadow: 0 14px 38px rgba(0,0,0,.22);
}

[data-testid="stVerticalBlockBorderWrapper"] > div {
    background: transparent !important;
}

[data-testid="stHorizontalBlock"] {
    gap: 1rem;
}

/* =====================================================
   INPUT LABELS
===================================================== */

.stTextInput label,
.stTextArea label,
.stNumberInput label,
.stDateInput label,
.stSelectbox label,
.stMultiSelect label,
.stSlider label {
    color: #FFFFFF !important;
    font-size: 12px !important;
    font-weight: 600 !important;
}

/* Input fields */

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    background: #F8FAF8 !important;
    color: #19372B !important;
    border: 1px solid #C6D7CC !important;
    border-radius: 9px !important;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #718278 !important;
}

div[data-baseweb="select"] > div {
    background: #F8FAF8 !important;
    border: 1px solid #C6D7CC !important;
    border-radius: 9px !important;
    color: #19372B !important;
}

div[data-baseweb="select"] span {
    color: #19372B !important;
}

/* Selected multiselect options */

.stMultiSelect [data-baseweb="tag"] {
    background: #DCEBDD !important;
    border: 1px solid #A8C8B0 !important;
}

.stMultiSelect [data-baseweb="tag"] span {
    color: #173F35 !important;
}

/* =====================================================
   REMOVE PINK AND PURPLE ACCENTS
===================================================== */

.stApp {
    accent-color: #2F7656 !important;
}

input,
textarea,
select {
    accent-color: #2F7656 !important;
}

.stTextInput input:focus,
.stNumberInput input:focus,
.stTextArea textarea:focus {
    border-color: #5C9875 !important;
    box-shadow: 0 0 0 1px #5C9875 !important;
}

div[data-baseweb="select"] > div:focus-within {
    border-color: #5C9875 !important;
    box-shadow: 0 0 0 1px #5C9875 !important;
}

/* Slider */

.stSlider [data-baseweb="slider"] div[role="slider"] {
    background-color: #A8D5B5 !important;
    border-color: #A8D5B5 !important;
}

.stSlider [data-baseweb="slider"] div[data-testid="stTickBar"] {
    background: #A8D5B5 !important;
}

/* =====================================================
   BUTTONS
===================================================== */

.stButton > button,
.stFormSubmitButton > button {
    background: #2F7656 !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(210,239,219,.3) !important;
    border-radius: 10px !important;
    min-height: 49px;
    font-weight: 700 !important;
    transition: 0.2s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #3B8A65 !important;
    color: #FFFFFF !important;
    border-color: #A8D5B5 !important;
    transform: translateY(-1px);
}

/* =====================================================
   ITINERARY CONTENT
===================================================== */

[data-testid="stMarkdownContainer"] {
    color: #FFFFFF;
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
    background: rgba(7,25,18,.85);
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

/* =====================================================
   BUDGET SUMMARY CARDS
===================================================== */

[data-testid="stMetric"] {
    background: rgba(25,67,49,.78);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 15px;
}

[data-testid="stMetricLabel"] {
    color: #D2E2D7 !important;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
}

/* =====================================================
   DOWNLOAD BUTTON
===================================================== */

.stDownloadButton > button {
    background: #173F35 !important;
    color: #FFFFFF !important;
    border: 1px solid #A8D5B5 !important;
    border-radius: 9px !important;
    font-weight: 700 !important;
    min-height: 45px;
}

.stDownloadButton > button:hover {
    background: #2F7656 !important;
    color: #FFFFFF !important;
}

/* =====================================================
   OTHER ELEMENTS
===================================================== */

hr {
    border-color: rgba(255,255,255,.25) !important;
}

.stCaption,
[data-testid="stCaptionContainer"] {
    color: #D2E2D7 !important;
}

[data-testid="stAlert"] {
    border-radius: 10px;
}

/* Footer */

.footer {
    text-align: center;
    color: #FFFFFF;
    font-size: 11px;
    letter-spacing: .6px;
    padding: 30px 0 10px;
    text-shadow: 0 2px 8px rgba(0,0,0,.7);
}

/* =====================================================
   RESPONSIVE DESIGN
===================================================== */

@media (max-width: 700px) {

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .hero {
        min-height: 280px;
        border-radius: 15px;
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

    .section-title {
        font-size: 26px;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 4. NAVIGATION AND IMAGE-ONLY HERO
# =====================================================

st.markdown("""
<div class="navbar">
    <div class="brand">JOURNEY STUDIO</div>
    <div class="nav-right">
        Explore &nbsp;·&nbsp; Plan &nbsp;·&nbsp; Discover
    </div>
</div>

<section class="hero"></section>
""", unsafe_allow_html=True)


# =====================================================
# 5. TRAVEL PLANNING FORM
# =====================================================

st.markdown("""
<div class="section-title">Plan your journey</div>

<div class="section-description">
Share your travel details and preferences to create
a journey designed around you.
</div>
""", unsafe_allow_html=True)


with st.form("journey_form"):

    # Destination information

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

    # Budget information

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

    # Travel preferences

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
        "Additional preferences",
        placeholder=(
            "Mention special requirements, preferred experiences "
            "or places you want to include."
        ),
        height=100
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

Create a detailed, realistic and personalized travel itinerary
using the information provided below.

TRAVEL DETAILS:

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

REQUIRED SECTIONS:

1. JOURNEY OVERVIEW

Explain the journey and summarize the travel experience.

2. DAY BY DAY ITINERARY

Create a separate heading for each day.

For every day include:
Suggested places to visit.
Activities and experiences.
Suggested time allocation.
Food recommendations.

3. ESTIMATED BUDGET BREAKDOWN

Include:
Transportation.
Accommodation.
Food.
Activities.
Other expenses.
Estimated total cost.

Explain whether the total fits the user's budget.

4. TRAVEL RECOMMENDATIONS

Include transportation suggestions, things to carry,
local tips and practical safety advice.

5. BUDGET OPTIMIZATION

Suggest practical ways to save money.

CONTENT AND FORMATTING RULES:

Do not use emojis.
Do not use hyphens or dash characters.
Do not use dash style bullet points.
Use numbered lists and clear headings.
Use natural and professional language.
Avoid generic AI style introductions.
Make every section relevant to the destination.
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
                    "written travel itineraries."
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

    result = response.choices[0].message.content

    return clean_generated_text(result)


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
# 9. DISPLAY TRAVEL RESULTS
# =====================================================

if st.session_state.journey_result:

    details = st.session_state.journey_details

    st.divider()

    st.markdown("""
    <div class="section-title">Your travel itinerary</div>

    <div class="section-description">
    Your personalized journey, organized in one place.
    </div>
    """, unsafe_allow_html=True)

    # Summary information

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

    # Full itinerary

    with st.container(border=True):

        st.markdown("### Your complete travel plan")

        st.markdown(
            st.session_state.journey_result
        )

    # Download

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

st.divider()

st.markdown("""
<div class="footer">
    Thoughtful planning for journeys worth remembering.
    <br><br>
    JOURNEY STUDIO
</div>
""", unsafe_allow_html=True)
