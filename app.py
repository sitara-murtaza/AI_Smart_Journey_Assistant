
import os
import streamlit as st
from groq import Groq
from dotenv import load_dotenv
from datetime import date

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

load_dotenv()

st.set_page_config(
    page_title="Musafirly | AI Smart Journey Assistant",
    layout="wide",
    initial_sidebar_state="collapsed"
)

GROQ_MODEL = "openai/gpt-oss-20b"

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except (KeyError, FileNotFoundError):
        api_key = None


# ==========================================
# 2. CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #F7F9FD;
    color: #10234D;
    font-family: Arial, sans-serif;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 1rem;
    padding-bottom: 2rem;
    max-width: 1450px;
}

#MainMenu, footer {
    visibility: hidden;
}

/* Navigation */

.nav-container {
    background: white;
    padding: 16px 22px;
    border-radius: 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 18px;
    box-shadow: 0 3px 15px rgba(20, 50, 100, 0.06);
}

.logo {
    font-size: 27px;
    font-weight: 800;
    color: #103778;
}

.logo-subtitle {
    font-size: 12px;
    color: #52627D;
}

.nav-links {
    font-size: 15px;
    color: #263653;
    text-align: center;
}

.nav-button {
    background: #103D87;
    color: white;
    padding: 13px 22px;
    border-radius: 30px;
    font-weight: bold;
}

/* Hero */

.hero {
    background-image:
        linear-gradient(
            90deg,
            rgba(255,255,255,0.95),
            rgba(255,255,255,0.65),
            rgba(255,255,255,0.05)
        ),
        url("https://images.unsplash.com/photo-1516483638261-f4dbaf036963?auto=format&fit=crop&w=2000&q=85");

    background-size: cover;
    background-position: center;
    min-height: 300px;
    border-radius: 16px;
    padding: 55px 35px;
    margin-bottom: 20px;
}

.hero h1 {
    color: #102653;
    font-size: 49px;
    font-weight: 800;
    line-height: 1.12;
    max-width: 600px;
}

.hero p {
    font-size: 21px;
    color: #1E365E;
    font-weight: 600;
}

/* Section headings */

.section-heading {
    color: #102653;
    font-size: 26px;
    font-weight: 800;
    margin-top: 22px;
    margin-bottom: 15px;
}

.form-title {
    color: #102653;
    font-size: 27px;
    font-weight: 800;
    margin-bottom: 15px;
}

/* Form styling */

.stTextInput label,
.stNumberInput label,
.stSelectbox label,
.stDateInput label,
.stSlider label,
.stMultiSelect label,
.stTextArea label {
    color: #172C52 !important;
    font-weight: 600 !important;
}

.stTextInput input,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"],
.stDateInput input,
.stTextArea textarea {
    background: white !important;
    border-radius: 9px !important;
    border-color: #DCE4F1 !important;
}

.stButton button,
.stFormSubmitButton button {
    background-color: #103D87 !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    height: 48px;
    font-weight: 700;
    width: 100%;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background-color: #0A2D68 !important;
    color: white !important;
}

/* Destination cards */

.destination-card {
    background: white;
    border: 1px solid #E4EAF4;
    border-radius: 13px;
    overflow: hidden;
    padding-bottom: 12px;
    box-shadow: 0 3px 12px rgba(20, 50, 100, 0.06);
    margin-bottom: 12px;
}

.destination-card img {
    width: 100%;
    height: 145px;
    object-fit: cover;
}

.destination-card h4 {
    color: #102653;
    margin: 10px 12px 3px;
    font-size: 17px;
}

.destination-card p {
    color: #586780;
    margin: 0 12px;
    font-size: 13px;
}

/* AI preview */

.ai-card {
    background: #EAF1FF;
    border-radius: 15px;
    padding: 22px;
    min-height: 260px;
}

.ai-card h3 {
    color: #102653;
    font-size: 23px;
}

.ai-card p {
    color: #34496C;
    font-size: 15px;
    line-height: 1.6;
}

/* Features */

.feature-box {
    background: white;
    border-radius: 12px;
    padding: 20px 12px;
    text-align: center;
    border: 1px solid #E7ECF5;
    min-height: 110px;
}

.feature-box h4 {
    color: #123778;
    font-size: 15px;
}

.feature-box p {
    color: #65748C;
    font-size: 12px;
}

/* Footer */

.footer {
    text-align: center;
    padding: 25px;
    color: #64748B;
    font-size: 13px;
}

/* Generated travel plan */

.travel-result {
    background: white;
    border: 1px solid #E4EAF4;
    border-radius: 14px;
    padding: 22px;
}

@media (max-width: 768px) {

    .hero {
        padding: 35px 20px;
        min-height: 240px;
    }

    .hero h1 {
        font-size: 34px;
    }

    .nav-links {
        display: none;
    }

}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. NAVIGATION HEADER
# ==========================================

st.html("""
<div class="nav-container">

    <div>
        <div class="logo">MUSAFIRLY</div>
        <div class="logo-subtitle">
            AI Smart Journey Assistant
        </div>
    </div>

    <div class="nav-links">
        Home &nbsp;&nbsp;
        About Us &nbsp;&nbsp;
        Travel Tips &nbsp;&nbsp;
        My Trips
    </div>

    <div class="nav-button">
        Plan Your Trip
    </div>

</div>
""")


# ==========================================
# 4. HERO SECTION
# ==========================================

st.html("""
<div class="hero">

    <h1>
        AI Smart Journey<br>
        Assistant
    </h1>

    <p>
        Plan. Explore. Travel Smarter.
    </p>

</div>
""")


# ==========================================
# 5. JOURNEY PLANNING FORM
# ==========================================

st.html("""
<div class="form-title">
    Plan Your Journey
</div>
""")

with st.container(border=True):

    with st.form("journey_form"):

        col1, col2, col3 = st.columns(3)

        with col1:
            origin = st.text_input(
                "Starting Location",
                placeholder="e.g. Faisalabad, Pakistan"
            )

        with col2:
            destination = st.text_input(
                "Destination",
                placeholder="e.g. Hunza, Pakistan"
            )

        with col3:
            start_date = st.date_input(
                "Travel Start Date",
                value=date.today(),
                min_value=date.today()
            )

        col4, col5, col6 = st.columns(3)

        with col4:
            duration = st.slider(
                "Number of Travel Days",
                min_value=1,
                max_value=30,
                value=5
            )

        with col5:
            budget = st.number_input(
                "Total Estimated Budget",
                min_value=0,
                value=50000,
                step=5000
            )

        with col6:
            currency = st.selectbox(
                "Currency",
                ["PKR", "USD", "EUR", "GBP", "AED"]
            )

        col7, col8 = st.columns(2)

        with col7:
            travelers = st.number_input(
                "Number of Travelers",
                min_value=1,
                max_value=20,
                value=2
            )

        with col8:
            travel_style = st.selectbox(
                "Travel Style",
                [
                    "Budget Friendly",
                    "Adventure",
                    "Luxury",
                    "Family Friendly",
                    "Relaxing",
                    "Cultural Exploration"
                ]
            )

        interests = st.multiselect(
            "Your Travel Interests",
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
            "Additional Preferences",
            placeholder="Tell us more about your ideal journey..."
        )

        submit = st.form_submit_button(
            "Generate My Smart Journey",
            use_container_width=True
        )


# ==========================================
# 6. POPULAR DESTINATIONS
# ==========================================

st.html("""
<div class="section-heading">
    Popular Destinations
</div>
""")

destinations = [
    (
        "Paris",
        "Romance and Culture",
        "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?auto=format&fit=crop&w=600&q=80"
    ),
    (
        "Santorini",
        "Beaches and Scenery",
        "https://images.unsplash.com/photo-1570077188670-e3a8d69ac5ff?auto=format&fit=crop&w=600&q=80"
    ),
    (
        "Tokyo",
        "Modern and Traditional",
        "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?auto=format&fit=crop&w=600&q=80"
    ),
    (
        "Dubai",
        "Luxury and Adventure",
        "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?auto=format&fit=crop&w=600&q=80"
    )
]

cols = st.columns(4)

for col, item in zip(cols, destinations):

    name, description, image_url = item

    with col:

        st.html(f"""
        <div class="destination-card">

            <img src="{image_url}" alt="{name}">

            <h4>{name}</h4>

            <p>{description}</p>

        </div>
        """)


# ==========================================
# 7. AI TRAVEL PLAN PREVIEW
# ==========================================

st.html("""
<div class="section-heading">
    Your AI Travel Plan
</div>
""")

col1, col2 = st.columns(2)

with col1:

    st.html("""
    <div class="ai-card">

        <h3>Your Personalized Journey</h3>

        <p>
            Let our AI assistant create a travel experience
            based on your destination, budget, interests
            and travel preferences.
        </p>

        <p>
            Receive a complete day-by-day itinerary,
            estimated expenses, transportation suggestions
            and personalized travel recommendations.
        </p>

    </div>
    """)

with col2:

    st.image(
        "https://images.unsplash.com/photo-1530789253388-582c481c54b0?auto=format&fit=crop&w=1000&q=85",
        use_container_width=True
    )


# ==========================================
# 8. AI JOURNEY GENERATION FUNCTION
# ==========================================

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

    prompt = f"""
    You are a professional AI Smart Journey Assistant.

    Create a personalized and practical travel itinerary.

    USER INFORMATION:

    Starting Location: {origin}
    Destination: {destination}
    Start Date: {start_date}
    Duration: {duration} days
    Budget: {budget} {currency}
    Travelers: {travelers}
    Travel Style: {travel_style}
    Interests: {", ".join(interests)}
    Additional Preferences: {additional_notes}

    INCLUDE THE FOLLOWING:

    1. Journey Overview
    2. Detailed Day-by-Day Itinerary
    3. Suggested Places and Activities
    4. Food Recommendations
    5. Estimated Budget Breakdown
    6. Transportation Suggestions
    7. Accommodation Recommendations
    8. Important Travel Tips
    9. Budget Optimization

    RULES:

    - Personalize the journey.
    - Respect the user's budget.
    - Provide realistic recommendations.
    - Clearly label prices as estimates.
    - Never invent live hotel availability.
    - Never claim to have checked live weather.
    - Mention when the budget is insufficient.
    - Use clear headings and readable Markdown.
    - Consider the number of travelers.
    - Include practical safety advice.

    Generate a detailed travel plan.
    """

    response = client.chat.completions.create(

        model=GROQ_MODEL,

        messages=[
            {
                "role": "system",
                "content": (
                    "You are a professional AI travel "
                    "planning assistant. Provide practical, "
                    "organized and personalized travel plans."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],

        max_tokens=2500
    )

    return response.choices[0].message.content


# ==========================================
# 9. DISPLAY GENERATED JOURNEY
# ==========================================

if submit:

    if not api_key:

        st.error(
            "Groq API key not found. "
            "Please configure GROQ_API_KEY."
        )

    elif not origin.strip() or not destination.strip():

        st.warning(
            "Please enter both starting location and destination."
        )

    elif not interests:

        st.warning(
            "Please select at least one travel interest."
        )

    else:

        with st.spinner(
            "Preparing your personalized travel journey..."
        ):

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

                st.success(
                    "Your personalized journey is ready!"
                )

                st.divider()

                st.html("""
                <div class="section-heading">
                    Your Complete Smart Travel Plan
                </div>
                """)

                with st.container(border=True):

                    st.markdown(result)

                st.download_button(
                    label="Download Your Travel Plan",
                    data=result,
                    file_name="my_smart_journey.md",
                    mime="text/markdown"
                )

            except Exception as e:

                st.error(
                    f"Something went wrong: {str(e)}"
                )


# ==========================================
# 10. FEATURES SECTION
# ==========================================

st.html("""
<div class="section-heading">
    Why Choose Musafirly?
</div>
""")

features = [
    (
        "Smart Recommendations",
        "Get personalized travel suggestions."
    ),
    (
        "Optimized Itineraries",
        "Save time and explore more."
    ),
    (
        "Best Travel Options",
        "Discover suitable accommodation."
    ),
    (
        "Travel Assistance",
        "Get helpful travel guidance."
    )
]

feature_cols = st.columns(4)

for col, feature in zip(feature_cols, features):

    title, description = feature

    with col:

        st.html(f"""
        <div class="feature-box">

            <h4>{title}</h4>

            <p>{description}</p>

        </div>
        """)


# ==========================================
# 11. FOOTER
# ==========================================

st.html("""
<div class="footer">

    <h3 style="color:#103D87;">MUSAFIRLY</h3>

    AI Smart Journey Assistant

    <p>
        Plan smarter. Explore more. Travel better.
    </p>

    © 2026 Musafirly. All Rights Reserved.

</div>
""")
