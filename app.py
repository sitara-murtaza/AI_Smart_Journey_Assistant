
import os
import re
import streamlit as st
from groq import Groq
from dotenv import load_dotenv
from datetime import date, timedelta

load_dotenv()

# --------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="AI Smart Journey Assistant",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

GROQ_MODEL = "openai/gpt-oss-20b"

# --------------------------------
# 2. CUSTOM CSS
# --------------------------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@500;600;700&display=swap');

:root {
    --forest: #174C3C;
    --forest-dark: #10382D;
    --cream: #F7F6F0;
    --white: #FFFFFF;
    --text: #26352F;
    --muted: #77847D;
    --border: #E5E9E3;
    --light-green: #EAF1EC;
}

.stApp {
    background: var(--cream);
    font-family: 'DM Sans', sans-serif;
    color: var(--text);
}

.block-container {
    max-width: 1180px;
    padding-top: 1.5rem;
    padding-bottom: 4rem;
}

header[data-testid="stHeader"] {
    background: transparent;
}

#MainMenu, footer {
    visibility: hidden;
}

/* Navigation */

.navbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 0 22px 0;
    border-bottom: 1px solid var(--border);
    margin-bottom: 35px;
}

.brand {
    font-size: 20px;
    font-weight: 800;
    color: var(--forest);
    letter-spacing: -0.7px;
}

.nav-tag {
    font-size: 12px;
    color: var(--muted);
    letter-spacing: 1px;
    text-transform: uppercase;
}

/* Hero */

.hero {
    background:
        linear-gradient(90deg, rgba(12,39,31,0.88), rgba(12,39,31,0.25)),
        url("https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?w=1800");
    background-size: cover;
    background-position: center;
    min-height: 330px;
    border-radius: 20px;
    padding: 55px 48px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    margin-bottom: 32px;
}

.hero-label {
    color: #D8E8D9;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
}

.hero h1 {
    color: white !important;
    font-family: 'Playfair Display', serif;
    font-size: clamp(34px, 5vw, 55px);
    line-height: 1.15;
    max-width: 600px;
    margin: 18px 0;
}

.hero p {
    color: #E6EEE8 !important;
    font-size: 15px;
    max-width: 470px;
    line-height: 1.8;
}

/* Sections */

.section-heading {
    font-family: 'Playfair Display', serif;
    font-size: 29px;
    color: var(--forest);
    margin-bottom: 7px;
}

.section-subtitle {
    color: var(--muted);
    font-size: 14px;
    margin-bottom: 25px;
}

/* Forms */

.stTextInput label,
.stTextArea label,
.stNumberInput label,
.stDateInput label,
.stSelectbox label,
.stMultiSelect label,
.stSlider label {
    color: var(--text) !important;
    font-weight: 600 !important;
    font-size: 13px !important;
}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    background: white !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
}

div[data-baseweb="select"] > div {
    background: white !important;
    border-color: var(--border) !important;
    border-radius: 10px !important;
}

/* Buttons */

.stButton > button,
.stFormSubmitButton > button {
    background: var(--forest) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 13px 22px !important;
    font-weight: 700 !important;
    min-height: 48px;
    transition: 0.2s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: var(--forest-dark) !important;
    color: white !important;
    transform: translateY(-1px);
}

/* Cards */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border: 1px solid var(--border);
    border-radius: 15px;
}

/* Generated content */

[data-testid="stMarkdownContainer"] p {
    color: var(--text);
    line-height: 1.8;
}

[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3 {
    color: var(--forest) !important;
    font-family: 'Playfair Display', serif;
}

[data-testid="stMarkdownContainer"] li {
    color: var(--text);
    line-height: 1.8;
}

[data-testid="stMarkdownContainer"] table {
    width: 100%;
    background: white;
    border-collapse: collapse;
}

[data-testid="stMarkdownContainer"] th {
    background: var(--forest);
    color: white;
    padding: 12px;
}

[data-testid="stMarkdownContainer"] td {
    padding: 12px;
    border-bottom: 1px solid var(--border);
}

hr {
    border-color: var(--border);
}

.stDownloadButton > button {
    background: white !important;
    color: var(--forest) !important;
    border: 1px solid var(--forest) !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
}

.footer {
    text-align: center;
    padding: 30px 0 10px;
    color: var(--muted);
    font-size: 12px;
}

</style>
""", unsafe_allow_html=True)

# --------------------------------
# 3. NAVIGATION AND HERO
# --------------------------------

st.markdown("""
<div class="navbar">
    <div class="brand">JOURNEY STUDIO</div>
    <div class="nav-tag">Personalized Travel Planning</div>
</div>

<div class="hero">
    <div class="hero-label">DISCOVER MORE. PLAN BETTER.</div>
    <h1>Your next journey<br>starts here.</h1>
    <p>
        Create a travel experience that fits your budget,
        interests and schedule with intelligent travel planning.
    </p>
</div>
""", unsafe_allow_html=True)

# --------------------------------
# 4. API CONFIGURATION
# --------------------------------

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except (KeyError, FileNotFoundError):
        api_key = None

# --------------------------------
# 5. TRAVEL PLANNING FORM
# --------------------------------

st.markdown("""
<div class="section-heading">Plan your journey</div>
<div class="section-subtitle">
Tell us a little about your trip. We'll help organize the rest.
</div>
""", unsafe_allow_html=True)

with st.form("journey_form"):

    st.markdown("#### Destination details")

    col1, col2 = st.columns(2)

    with col1:
        origin = st.text_input(
            "Starting location",
            placeholder="e.g. Faisalabad, Pakistan"
        )

        destination = st.text_input(
            "Where do you want to go?",
            placeholder="e.g. Hunza, Pakistan"
        )

    with col2:
        start_date = st.date_input(
            "Travel start date",
            value=date.today(),
            min_value=date.today()
        )

        duration = st.slider(
            "Trip duration (days)",
            min_value=1,
            max_value=30,
            value=5
        )

    st.divider()

    st.markdown("#### Budget and travelers")

    col3, col4, col5 = st.columns(3)

    with col3:
        budget = st.number_input(
            "Total budget",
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

    st.markdown("#### Your travel preferences")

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
            "What interests you?",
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
        placeholder="Add your preferences, special requirements or other details..."
    )

    st.write("")

    submit = st.form_submit_button(
        "Generate my travel plan",
        use_container_width=True
    )

# --------------------------------
# 6. REMOVE EMOJIS AND DASHES
# --------------------------------

def clean_generated_text(text):

    # Remove common emoji and pictographic characters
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

        # Remove dash-style bullet prefixes
        line = re.sub(r"^\s*[-•]\s+", "", line)

        # Remove dash characters from generated text
        line = re.sub(r"[-‐‑‒–—]", " ", line)

        cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


# --------------------------------
# 7. AI ITINERARY GENERATION
# --------------------------------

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
You are a professional travel planner.

Create a detailed, realistic and personalized travel itinerary.

TRAVEL DETAILS:

Starting Location: {origin}
Destination: {destination}
Start Date: {start_date}
End Date: {end_date}
Duration: {duration} days
Total Budget: {budget} {currency}
Travelers: {travelers}
Travel Style: {travel_style}
Interests: {", ".join(interests)}
Additional Preferences: {additional_notes}

ORGANIZE THE RESPONSE USING THESE SECTIONS:

1. Journey Overview

Give a short introduction to the trip.

2. Day by Day Itinerary

For every day include:
Suggested places to visit.
Activities and experiences.
Suggested time allocation.
Food recommendations.

3. Estimated Budget Breakdown

Include:
Transportation.
Accommodation.
Food.
Activities.
Other expenses.
Estimated total.

4. Travel Recommendations

Include practical suggestions, things to carry,
local travel tips and general safety advice.

5. Budget Optimization

Explain how the traveler can manage expenses
without compromising their preferences.

IMPORTANT CONTENT RULES:

Do not use emojis.
Do not use hyphens, dashes or dash-style bullet points.
Do not use decorative symbols.
Use numbered sections and clear headings.
Write in natural, professional and human language.
Avoid repetitive AI-style introductions.
Keep the suggestions relevant to the destination.
Make all prices clearly labeled as estimates.
Do not invent live hotel prices, bookings or weather information.
Do not claim to have checked real-time availability.
If the budget is insufficient, explain why and suggest alternatives.
Make the output detailed but easy to read.
"""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an experienced travel consultant. "
                    "Create useful, natural and well-organized "
                    "travel plans based on user requirements."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        max_tokens=3000,
        temperature=0.6
    )

    return clean_generated_text(
        response.choices[0].message.content
    )


# --------------------------------
# 8. DISPLAY RESULTS
# --------------------------------

if submit:

    if not api_key:
        st.error("Groq API key was not found. Please configure it.")

    elif not origin.strip() or not destination.strip():
        st.warning("Please enter both your starting location and destination.")

    elif not interests:
        st.warning("Please select at least one travel interest.")

    elif budget <= 0:
        st.warning("Please enter a valid travel budget.")

    else:

        st.divider()

        st.markdown("""
        <div class="section-heading">Your personalized journey</div>
        <div class="section-subtitle">
        Your travel plan is being prepared based on your preferences.
        </div>
        """, unsafe_allow_html=True)

        with st.spinner("Preparing your travel itinerary..."):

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

                st.success("Your travel plan is ready.")

                with st.container(border=True):

                    st.markdown(
                        f"### {origin} to {destination}"
                    )

                    st.caption(
                        f"{start_date} | {duration} days | "
                        f"{travelers} traveler(s) | "
                        f"{travel_style}"
                    )

                    st.divider()

                    st.markdown(result)

                st.download_button(
                    label="Download your travel itinerary",
                    data=result,
                    file_name="my_travel_itinerary.md",
                    mime="text/markdown",
                    use_container_width=True
                )

            except Exception as error:
                st.error(
                    f"Unable to generate your travel plan: {error}"
                )


# --------------------------------
# 9. FOOTER
# --------------------------------

st.markdown("""
<div class="footer">
    A smarter way to plan your next journey.
</div>
""", unsafe_allow_html=True)
