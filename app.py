
import os
import streamlit as st
from groq import Groq
from dotenv import load_dotenv
from datetime import date

# --------------------------------
# 1. Load Environment Variables
# --------------------------------

load_dotenv()

st.set_page_config(
    page_title="AI Smart Journey Assistant",
    page_icon="🌍",
    layout="wide"
)

# --------------------------------
# 2. Custom Styling
# --------------------------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');

* {
    font-family: 'Poppins', sans-serif;
}

.stApp {
    background-color: #FFFFFF;
}

.block-container {
    max-width: 1250px;
    padding-top: 1rem;
    padding-bottom: 3rem;
}

/* Hide Streamlit Header */

header {
    visibility: hidden;
    height: 0px;
}

/* Navigation */

.navbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 5px 22px 5px;
}

.logo {
    font-size: 24px;
    font-weight: 800;
    color: #173F36;
    letter-spacing: 1px;
}

.nav-links {
    display: flex;
    gap: 35px;
    font-size: 13px;
    color: #333333;
}

.nav-links span {
    cursor: pointer;
}

/* Hero Section */

.hero {
    height: 450px;
    border-radius: 13px;
    background-image:
    linear-gradient(
        90deg,
        rgba(0,0,0,0.50),
        rgba(0,0,0,0.05)
    ),
    url("https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?w=1600");

    background-size: cover;
    background-position: center;
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    padding: 45px;
    color: white;
    margin-bottom: 55px;
}

.hero h1 {
    font-size: 43px;
    line-height: 1.18;
    font-weight: 600;
    max-width: 650px;
    color: white;
}

.hero-right {
    max-width: 240px;
    padding-bottom: 8px;
    font-size: 14px;
    line-height: 1.7;
    color: white;
}

.hero-right p {
    color: white;
}

.hero-button {
    background: white;
    color: #173F36;
    padding: 11px 20px;
    border-radius: 5px;
    display: inline-block;
    font-size: 12px;
    font-weight: 600;
    margin-top: 8px;
}

/* Section Heading */

.section-heading {
    font-size: 30px;
    line-height: 1.35;
    font-weight: 600;
    color: #202020;
}

.section-description {
    color: #858585;
    font-size: 13px;
    line-height: 1.8;
}

/* Service Cards */

.service-card {
    padding: 12px 5px 25px 5px;
}

.service-icon {
    font-size: 26px;
    margin-bottom: 13px;
}

.service-card h4 {
    font-size: 16px;
    font-weight: 600;
    color: #222222;
}

.service-card p {
    font-size: 11px;
    color: #858585;
    line-height: 1.7;
}

/* Destination Section */

.destination-section {
    background: #F8F9F8;
    padding: 40px 30px;
    border-radius: 12px;
    margin-top: 35px;
    margin-bottom: 50px;
}

.destination-title {
    font-size: 29px;
    font-weight: 600;
    line-height: 1.4;
    color: #202020;
}

.destination-description {
    color: #888888;
    font-size: 12px;
    line-height: 1.8;
}

.destination-image {
    width: 100%;
    height: 220px;
    object-fit: cover;
    border-radius: 10px;
}

.destination-small {
    width: 100%;
    height: 105px;
    object-fit: cover;
    border-radius: 10px;
}

.destination-name {
    font-size: 17px;
    font-weight: 600;
    color: #222222;
}

.destination-info {
    color: #888888;
    font-size: 11px;
    line-height: 1.7;
}

/* Travel Form */

.form-heading {
    text-align: center;
    font-size: 32px;
    font-weight: 600;
    color: #173F36;
    margin-bottom: 5px;
}

.form-subtitle {
    text-align: center;
    font-size: 13px;
    color: #858585;
    margin-bottom: 30px;
}

div[data-testid="stForm"] {
    background: #FAFBFA;
    border: 1px solid #E8EDEA;
    border-radius: 15px;
    padding: 30px;
}

label {
    color: #333333 !important;
    font-weight: 500 !important;
}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    border-radius: 7px !important;
    border-color: #DCE4DF !important;
}

.stButton > button,
.stFormSubmitButton > button {
    background-color: #173F36;
    color: white;
    border-radius: 7px;
    border: none;
    height: 48px;
    font-weight: 600;
    width: 100%;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background-color: #245D4C;
    color: white;
}

/* Footer */

.footer {
    text-align: center;
    color: #888888;
    font-size: 12px;
    padding: 25px;
    margin-top: 40px;
    border-top: 1px solid #EEEEEE;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------
# 3. Website Navigation
# --------------------------------

st.markdown("""
<div class="navbar">

    <div class="logo">
        SCAPIA
    </div>

    <div class="nav-links">
        <span>Home</span>
        <span>About Us</span>
        <span>Trip</span>
        <span>Contact</span>
    </div>

    <div style="font-size:13px;color:#333;">
        🌐 EN
    </div>

</div>
""", unsafe_allow_html=True)


# --------------------------------
# 4. Hero Section
# --------------------------------

st.markdown("""
<div class="hero">

    <div>
        <h1>
            Let's Explore<br>
            Destinations You've<br>
            Only Imagined.
        </h1>
    </div>

    <div class="hero-right">

        <p>
            Explore new horizons,<br>
            experience new cultures, and<br>
            create lasting memories.
        </p>

        <div class="hero-button">
            Plan Your Trip
        </div>

    </div>

</div>
""", unsafe_allow_html=True)


# --------------------------------
# 5. Travel Services Section
# --------------------------------

st.markdown("""
<div style="display:flex;
            justify-content:space-between;
            align-items:center;
            margin-bottom:25px;">

    <div class="section-heading">
        Step Into Your Gateway<br>
        To Smooth, Stress-Free,<br>
        And Seamless Travel
    </div>

    <div class="section-description">
        Experience a world of convenience and<br>
        adventure with our trusted services.
    </div>

</div>
""", unsafe_allow_html=True)


col1, col2, col3, col4 = st.columns(4)

services = [
    ("Flight Booking",
     "Find the best routes and prices with ease for your next adventure."),

    ("Hotel Reservation",
     "Stay at handpicked hotels that blend comfort with exceptional hospitality."),

    ("Tailored Tours",
     "Personalized travel experiences designed to match your unique style."),

    ("Visa Assistance",
     "Hassle-free visa processing to open doors to your destinations.")
]

for col, service in zip([col1, col2, col3, col4], services):

    with col:

        st.markdown(f"""
        <div class="service-card">

            <div class="service-icon">
                {service[0]}
            </div>

            <h4>{service[1]}</h4>

            <p>{service[2]}</p>

        </div>
        """, unsafe_allow_html=True)


# --------------------------------
# 6. Discover Destinations Section
# --------------------------------

st.markdown("""
<div class="destination-section">

    <div style="display:flex;
                gap:30px;
                align-items:center;
                flex-wrap:wrap;">

        <div style="flex:1;min-width:180px;">

            <div class="destination-title">
                Discover Our<br>
                Handpicked<br>
                Destinations
            </div>

            <p class="destination-description">
                Experience a world of convenience
                and adventure with our travel
                recommendations.
            </p>

        </div>

        <div style="flex:1.2;min-width:200px;">

            <img class="destination-image"
            src="https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=700">

        </div>

        <div style="flex:1;min-width:180px;">

            <div class="destination-name">
                Bali, Indonesia
            </div>

            <p class="destination-info">
                Soak up the tropical beauty of Bali,
                where stunning beaches meet vibrant
                culture and lush landscapes.
            </p>

            <img class="destination-small"
            src="https://images.unsplash.com/photo-1518548419970-58e3b4079ab2?w=700">

        </div>

    </div>

</div>
""", unsafe_allow_html=True)


# --------------------------------
# 7. Groq API Configuration
# --------------------------------

GROQ_MODEL = "openai/gpt-oss-20b"

api_key = os.getenv("GROQ_API_KEY")

# Also support Streamlit Cloud secrets

if not api_key:

    try:
        api_key = st.secrets["GROQ_API_KEY"]

    except (KeyError, FileNotFoundError):
        api_key = None


# --------------------------------
# 8. User Input Form
# --------------------------------

st.markdown("""
<div class="form-heading">
    Plan Your Perfect Journey
</div>

<div class="form-subtitle">
    Tell us about your travel preferences and let AI
    create a personalized travel experience for you.
</div>
""", unsafe_allow_html=True)


with st.form("journey_form"):

    col1, col2 = st.columns(2)

    with col1:

        origin = st.text_input(
            "Starting Location",
            placeholder="e.g. Faisalabad, Pakistan"
        )

        destination = st.text_input(
            "Destination",
            placeholder="e.g. Hunza, Pakistan"
        )

        start_date = st.date_input(
            "Travel Start Date",
            value=date.today()
        )

        duration = st.slider(
            "Number of Travel Days",
            min_value=1,
            max_value=30,
            value=5
        )

    with col2:

        budget = st.number_input(
            "Total Estimated Budget",
            min_value=0,
            value=50000,
            step=5000
        )

        currency = st.selectbox(
            "Currency",
            ["PKR", "USD", "EUR", "GBP", "AED"]
        )

        travelers = st.number_input(
            "Number of Travelers",
            min_value=1,
            max_value=20,
            value=2
        )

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

    st.markdown("### Your Interests")

    interests = st.multiselect(
        "What would you like to explore?",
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
        "Additional Preferences (Optional)",
        placeholder="Tell us anything else about your journey..."
    )

    submit = st.form_submit_button(
        "Generate My Smart Journey"
    )


# --------------------------------
# 9. AI Journey Generation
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

    prompt = f"""
    You are an intelligent AI Smart Journey Assistant.

    Your job is to create personalized, practical,
    and well-organized travel itineraries.

    USER TRAVEL INFORMATION:

    Starting Location: {origin}
    Destination: {destination}
    Start Date: {start_date}
    Duration: {duration} days
    Total Budget: {budget} {currency}
    Number of Travelers: {travelers}
    Travel Style: {travel_style}
    Interests: {", ".join(interests)}
    Additional Preferences: {additional_notes}

    YOUR TASK:

    Create a personalized travel plan using the
    information provided by the user.

    Include these sections:

    1. Journey Overview
       - Starting location
       - Destination
       - Duration
       - Travel style

    2. Day-by-Day Itinerary
       - Day 1, Day 2, etc.
       - Suggested places to visit
       - Activities
       - Suggested time allocation
       - Food recommendations

    3. Estimated Budget Breakdown
       - Transportation
       - Accommodation
       - Food
       - Activities
       - Other expenses
       - Total estimated cost

    4. Travel Recommendations
       - Important things to carry
       - Transportation suggestions
       - Local travel tips
       - Practical safety advice

    5. Budget Optimization
       - Suggest ways to save money.
       - Keep suggestions within the user's budget.

    IMPORTANT RULES:

    - Personalize the journey according to the user's interests.
    - Respect the provided budget.
    - Make the itinerary realistic.
    - Do not invent exact hotel prices or live availability.
    - Clearly label costs as estimates.
    - If information is uncertain, say so.
    - Do not claim to have checked live bookings or weather.
    - Use clear headings and readable Markdown.
    - If the budget seems insufficient, explain why
      and suggest reasonable alternatives.

    Generate a detailed and useful travel plan.
    """

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a professional AI travel "
                    "planning assistant. Give practical, "
                    "organized, and personalized advice."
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


# --------------------------------
# 10. Display AI Response
# --------------------------------

if submit:

    if not api_key:

        st.error(
            "Groq API key not found. "
            "Please configure your GROQ_API_KEY."
        )

    elif not origin.strip() or not destination.strip():

        st.warning(
            "Please enter both your starting location "
            "and destination."
        )

    elif not interests:

        st.warning(
            "Please select at least one travel interest."
        )

    else:

        with st.spinner(
            "AI is preparing your personalized journey..."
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

                st.subheader("Your Smart Travel Plan")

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


# --------------------------------
# 11. Footer
# --------------------------------

st.markdown("""
<div class="footer">
    AI Smart Journey Assistant |
    Powered by Groq AI
    <br><br>
    Explore More. Travel Better. Create Memories.
</div>
""", unsafe_allow_html=True)
