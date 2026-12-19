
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
    page_title="AI Smart Journey Assistant",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

GROQ_MODEL = "openai/gpt-oss-20b"

# =====================================================
# 2. COLOR PALETTE
# =====================================================

FOREST = "#173F35"
DARK_FOREST = "#102F28"
SOFT_GREEN = "#DCE8DC"
LIGHT_GREEN = "#EDF3ED"
CREAM = "#F7F5ED"
WHITE = "#FFFFFF"
TEXT = "#26352F"
MUTED = "#77847D"
BORDER = "#E5E9E3"

# =====================================================
# 3. CUSTOM CSS
# =====================================================

st.markdown(f"""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@500;600;700&display=swap');

:root {{
    --forest: {FOREST};
    --dark-forest: {DARK_FOREST};
    --cream: {CREAM};
    --soft-green: {SOFT_GREEN};
    --light-green: {LIGHT_GREEN};
    --white: {WHITE};
    --text: {TEXT};
    --muted: {MUTED};
    --border: {BORDER};
}}

.stApp {{
    background-color: var(--cream);
    font-family: 'DM Sans', sans-serif;
    color: var(--text);
}}

.block-container {{
    max-width: 1200px;
    padding-top: 1.5rem;
    padding-bottom: 4rem;
}}

#MainMenu, footer {{
    visibility: hidden;
}}

header[data-testid="stHeader"] {{
    background: transparent;
}}

/* Navigation */

.navbar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 0 22px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 30px;
}}

.brand {{
    font-size: 20px;
    font-weight: 800;
    letter-spacing: -0.6px;
    color: var(--forest);
}}

.nav-right {{
    font-size: 12px;
    color: var(--muted);
    font-weight: 600;
    letter-spacing: 1px;
    text-transform: uppercase;
}}

/* Hero section */

.hero {{
    background:
        linear-gradient(
            90deg,
            rgba(16,47,40,0.91),
            rgba(16,47,40,0.30)
        ),
        url("https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?w=1800");
    background-size: cover;
    background-position: center;
    border-radius: 20px;
    min-height: 350px;
    padding: 55px 50px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    margin-bottom: 40px;
}}

.hero-label {{
    color: #DCE8DC;
    font-size: 12px;
    letter-spacing: 2px;
    font-weight: 700;
}}

.hero h1 {{
    color: white !important;
    font-family: 'Playfair Display', serif;
    font-size: clamp(35px, 5vw, 55px);
    line-height: 1.15;
    max-width: 600px;
    margin: 18px 0;
}}

.hero p {{
    color: #E6EEE8 !important;
    font-size: 15px;
    line-height: 1.8;
    max-width: 470px;
}}

/* Section headings */

.section-title {{
    color: var(--forest);
    font-family: 'Playfair Display', serif;
    font-size: 29px;
    font-weight: 600;
    margin-bottom: 5px;
}}

.section-description {{
    color: var(--muted);
    font-size: 14px;
    margin-bottom: 24px;
}}

.subheading {{
    color: var(--forest);
    font-size: 16px;
    font-weight: 700;
    margin: 8px 0 16px;
}}

/* Form styling */

.stTextInput label,
.stTextArea label,
.stNumberInput label,
.stDateInput label,
.stSelectbox label,
.stMultiSelect label,
.stSlider label {{
    color: var(--text) !important;
    font-size: 13px !important;
    font-weight: 600 !important;
}}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {{
    background-color: white !important;
    color: var(--text) !important;
    border: 1px solid var(--border) !important;
    border-radius: 9px !important;
}}

div[data-baseweb="select"] > div {{
    background-color: white !important;
    border-color: var(--border) !important;
    border-radius: 9px !important;
}}

.stMultiSelect span {{
    color: var(--text) !important;
}}

/* Buttons */

.stButton > button,
.stFormSubmitButton > button {{
    background-color: var(--forest) !important;
    color: white !important;
    border: none !important;
    border-radius: 9px !important;
    min-height: 47px;
    font-weight: 700 !important;
    transition: 0.2s ease;
}}

.stButton > button:hover,
.stFormSubmitButton > button:hover {{
    background-color: var(--dark-forest) !important;
    transform: translateY(-1px);
    color: white !important;
}}

/* Cards */

div[data-testid="stVerticalBlockBorderWrapper"] {{
    background-color: white;
    border: 1px solid var(--border);
    border-radius: 15px;
}}

/* Generated content */

[data-testid="stMarkdownContainer"] {{
    color: var(--text);
}}

[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3 {{
    color: var(--forest) !important;
    font-family: 'Playfair Display', serif;
}}

[data-testid="stMarkdownContainer"] p {{
    color: var(--text);
    line-height: 1.8;
}}

[data-testid="stMarkdownContainer"] li {{
    color: var(--text);
    line-height: 1.8;
}}

[data-testid="stMarkdownContainer"] table {{
    width: 100%;
    background: white;
    border-collapse: collapse;
}}

[data-testid="stMarkdownContainer"] th {{
    background: var(--forest);
    color: white;
    padding: 12px;
}}

[data-testid="stMarkdownContainer"] td {{
    padding: 12px;
    border-bottom: 1px solid var(--border);
}}

.stDownloadButton > button {{
    background-color: white !important;
    color: var(--forest) !important;
    border: 1px solid var(--forest) !important;
    border-radius: 9px !important;
    font-weight: 700 !important;
    min-height: 45px;
}}

hr {{
    border-color: var(--border);
}}

.footer {{
    text-align: center;
    color: var(--muted);
    font-size: 12px;
    padding: 35px 0 10px;
}}

@media (max-width: 700px) {{
    .hero {{
        padding: 30px 24px;
        min-height: 290px;
    }}

    .hero h1 {{
        font-size: 36px;
    }}

    .navbar {{
        gap: 10px;
    }}

    .brand {{
        font-size: 16px;
    }}

    .nav-right {{
        font-size: 9px;
    }}
}}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 4. NAVIGATION AND HERO
# =====================================================

st.markdown("""
<div class="navbar">
    <div class="brand">JOURNEY STUDIO</div>
    <div class="nav-right">Explore • Plan • Discover</div>
</div>

<div class="hero">
    <div class="hero-label">YOUR NEXT ADVENTURE BEGINS HERE</div>

    <h1>Discover places.<br>Make memories.</h1>

    <p>
        Plan your next journey with personalized itineraries,
        thoughtful recommendations and smart budget planning.
    </p>
</div>
""", unsafe_allow_html=True)


# =====================================================
# 5. GROQ API CONFIGURATION
# =====================================================

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except (KeyError, FileNotFoundError):
        api_key = None


# =====================================================
# 6. TRAVEL PLANNING FORM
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
        '<div class="subheading">Destination details</div>',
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
        '<div class="subheading">Budget and travelers</div>',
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

    # Preferences

    st.markdown(
        '<div class="subheading">Travel preferences</div>',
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
            "Tell us about any special requirements "
            "or experiences you would like to include."
        ),
        height=100
    )

    st.write("")

    submit = st.form_submit_button(
        "Generate my travel itinerary",
        use_container_width=True
    )


# =====================================================
# 7. GENERATED TEXT CLEANER
# =====================================================

def clean_generated_text(text):

    # Remove common emoji and pictographic characters.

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

        # Remove dash-style bullet prefixes.

        line = re.sub(r"^\s*[-•]\s+", "", line)

        # Replace dash characters in generated text.

        line = re.sub(r"[-‐‑‒–—]", " ", line)

        cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


# =====================================================
# 8. AI ITINERARY GENERATION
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

For each day include:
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
# 9. GENERATE AND STORE RESULTS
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

        with st.spinner("Preparing your personalized journey..."):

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
# 10. DISPLAY TRAVEL RESULTS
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

    st.write("")

    # Full itinerary

    with st.container(border=True):

        st.markdown("### Your complete travel plan")

        st.markdown(
            st.session_state.journey_result
        )

    st.write("")

    # Download

    st.download_button(
        label="Download travel itinerary",
        data=st.session_state.journey_result,
        file_name="my_travel_itinerary.md",
        mime="text/markdown",
        use_container_width=True
    )


# =====================================================
# 11. FOOTER
# =====================================================

st.divider()

st.markdown("""
<div class="footer">
    Thoughtful planning for journeys worth remembering.
    <br><br>
    JOURNEY STUDIO
</div>
""", unsafe_allow_html=True)
