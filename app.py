
import os
import io
from datetime import date, timedelta
from xml.sax.saxutils import escape

import streamlit as st
from groq import Groq
from dotenv import load_dotenv

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

load_dotenv()

# ==================================================
# CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Musafirly | AI Smart Journey Assistant",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="collapsed"
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")


# ==================================================
# POPULAR DESTINATIONS
# ==================================================

POPULAR_DESTINATIONS = [
    {"country": "France", "city": "Paris",
     "image": "photo-1502602898657-3e91760cbb34"},

    {"country": "Greece", "city": "Santorini",
     "image": "photo-1570077188670-e3a8d69ac5ff"},

    {"country": "Japan", "city": "Tokyo",
     "image": "photo-1540959733332-eab4deabeeaf"},

    {"country": "UAE", "city": "Dubai",
     "image": "photo-1512453979798-5ea266f8880c"},

    {"country": "Italy", "city": "Rome",
     "image": "photo-1552832230-c0197dd311b5"},

    {"country": "Turkey", "city": "Istanbul",
     "image": "photo-1524231757912-21f4fe3a7200"},

    {"country": "Switzerland", "city": "Interlaken",
     "image": "photo-1531366936337-7c912a4589a7"},

    {"country": "Maldives", "city": "Malé",
     "image": "photo-1514282401047-d79a71a590e8"}
]


# ==================================================
# SESSION STATE
# ==================================================

defaults = {
    "page": "home",
    "selected_destination": "",
    "travel_result": "",
    "trip_data": {}
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# CUSTOM CSS
# ==================================================

st.html("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700;800&display=swap');

* {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background-color: #f8fafc;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.brand {
    font-size: 29px;
    font-weight: 800;
    color: #123b35;
    letter-spacing: -1px;
}

.brand span {
    color: #d49a55;
}

.tagline {
    font-size: 12px;
    color: #64748b;
    margin-top: -5px;
}

.hero {
    background: linear-gradient(
        110deg,
        rgba(12, 47, 43, 0.96),
        rgba(24, 83, 72, 0.91)
    );
    padding: 65px 45px;
    border-radius: 22px;
    color: white;
    margin-top: 20px;
    margin-bottom: 35px;
}

.hero h1 {
    font-family: 'Playfair Display', serif;
    font-size: 48px;
    line-height: 1.2;
    color: white;
    margin-bottom: 15px;
}

.hero p {
    color: #e1eee9;
    font-size: 16px;
    line-height: 1.8;
    max-width: 650px;
}

.section-title {
    font-family: 'Playfair Display', serif;
    font-size: 30px;
    color: #123b35;
    font-weight: 700;
    margin-top: 30px;
    margin-bottom: 8px;
}

.section-subtitle {
    color: #64748b;
    font-size: 14px;
    margin-bottom: 20px;
}

.destination-card {
    background: white;
    border-radius: 15px;
    overflow: hidden;
    border: 1px solid #e8edf0;
    margin-bottom: 8px;
}

.destination-card img {
    width: 100%;
    height: 175px;
    object-fit: cover;
    display: block;
}

.destination-info {
    padding: 13px 15px 3px 15px;
}

.destination-info h3 {
    color: #123b35;
    font-size: 17px;
    margin: 0;
}

.destination-info p {
    color: #64748b;
    font-size: 13px;
    margin-top: 5px;
}

div.stButton > button {
    border-radius: 9px;
    border: 1px solid #174e43;
    background: #174e43;
    color: white;
    font-weight: 600;
    padding: 10px 18px;
    transition: 0.2s;
}

div.stButton > button:hover {
    background: #d49a55;
    border-color: #d49a55;
    color: white;
}

div.stDownloadButton > button {
    background: #174e43;
    color: white;
    border: none;
    border-radius: 9px;
    padding: 12px 20px;
}

div.stDownloadButton > button:hover {
    background: #d49a55;
    color: white;
}

div[data-testid="stForm"] {
    background: white;
    border: 1px solid #e5e9ed;
    border-radius: 15px;
    padding: 25px;
}

.travel-intro {
    min-height: 610px;
    border-radius: 18px;
    overflow: hidden;
    background-image:
        linear-gradient(
            180deg,
            rgba(12, 47, 43, 0.25),
            rgba(12, 47, 43, 0.94)
        ),
        url("https://images.unsplash.com/photo-1470770841072-f978cf4d019e?auto=format&fit=crop&w=1000&q=85");
    background-size: cover;
    background-position: center;
    padding: 35px 28px;
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
    color: white;
}

.travel-intro .eyebrow {
    color: #e6bd83;
    font-size: 11px;
    letter-spacing: 2px;
    font-weight: 700;
    margin-bottom: 15px;
}

.travel-intro h2 {
    font-family: 'Playfair Display', serif;
    color: white;
    font-size: 35px;
    line-height: 1.25;
    margin-bottom: 15px;
}

.travel-intro p {
    color: #e4eee9;
    font-size: 14px;
    line-height: 1.8;
}

.travel-intro ul {
    padding-left: 18px;
    color: white;
    font-size: 13px;
    line-height: 2.2;
}

.form-heading {
    font-family: 'Playfair Display', serif;
    color: #123b35;
    font-size: 29px;
    font-weight: 700;
}

.form-description {
    color: #64748b;
    font-size: 13px;
    line-height: 1.7;
    margin-bottom: 20px;
}

.feature-box {
    background: white;
    border: 1px solid #e5e9ed;
    border-radius: 13px;
    padding: 20px;
    min-height: 125px;
}

.feature-box h4 {
    color: #174e43;
    font-size: 15px;
    margin-bottom: 7px;
}

.feature-box p {
    color: #64748b;
    font-size: 12px;
    line-height: 1.7;
}

.footer {
    text-align: center;
    color: #000000;
    font-size: 13px;
    padding: 30px 0 10px 0;
    margin-top: 45px;
    border-top: 1px solid #e5e9ed;
}

.small-label {
    color: #d49a55;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
}

@media (max-width: 768px) {
    .travel-intro {
        min-height: 390px;
        margin-bottom: 15px;
    }

    .travel-intro h2 {
        font-size: 29px;
    }

    .hero h1 {
        font-size: 34px;
    }
}

</style>
""")


# ==================================================
# HEADER
# ==================================================

def show_header():

    col1, col2 = st.columns([3, 1])

    with col1:

        st.html("""
        <div class="brand">MUSAFIR<span>LY</span></div>
        <div class="tagline">Discover More. Travel Better.</div>
        """)

    with col2:

        if st.button(
            "Plan Your Trip",
            use_container_width=True
        ):

            st.session_state.page = "explore"
            st.session_state.travel_result = ""

            st.rerun()


# ==================================================
# DESTINATION SELECTION
# ==================================================

def select_destination(city):

    st.session_state.selected_destination = city
    st.session_state.page = "planner"
    st.session_state.travel_result = ""

    st.rerun()


# ==================================================
# POPULAR DESTINATIONS
# ==================================================

def show_destinations():

    st.html("""
    <div class="section-title">Popular Destinations</div>
    <div class="section-subtitle">
        Discover some of the world's most beautiful travel destinations.
    </div>
    """)

    for row in range(2):

        cols = st.columns(4)

        for col_index, col in enumerate(cols):

            destination = POPULAR_DESTINATIONS[
                row * 4 + col_index
            ]

            city = destination["city"]
            country = destination["country"]

            image_url = (
                f"https://images.unsplash.com/"
                f"{destination['image']}"
                "?auto=format&fit=crop&w=700&q=80"
            )

            with col:

                st.html(f"""
                <div class="destination-card">
                    <img src="{image_url}">
                    <div class="destination-info">
                        <h3>{city}</h3>
                        <p>{country}</p>
                    </div>
                </div>
                """)

                if st.button(
                    f"Explore {city}",
                    key=f"destination_{city}",
                    use_container_width=True
                ):

                    select_destination(f"{city}, {country}")

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:

        if st.button(
            "Explore All Destinations",
            use_container_width=True
        ):

            st.session_state.page = "explore"
            st.rerun()


# ==================================================
# HOME PAGE
# ==================================================

def show_home():

    st.html("""
    <div class="hero">

        <div class="small-label">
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

    show_destinations()

    st.html("""
    <div class="section-title">
        Why Plan Your Journey With Musafirly?
    </div>

    <div class="section-subtitle">
        Everything you need to make your journey memorable.
    </div>
    """)

    c1, c2, c3 = st.columns(3)

    with c1:
        st.html("""
        <div class="feature-box">
            <h4>Smart Trip Planning</h4>
            <p>
                Generate personalized travel itineraries according
                to your preferences and travel dates.
            </p>
        </div>
        """)

    with c2:
        st.html("""
        <div class="feature-box">
            <h4>Budget Management</h4>
            <p>
                Explore estimated travel expenses and organize
                your trip according to your budget.
            </p>
        </div>
        """)

    with c3:
        st.html("""
        <div class="feature-box">
            <h4>Personalized Experiences</h4>
            <p>
                Discover attractions, local experiences and
                activities that match your interests.
            </p>
        </div>
        """)


# ==================================================
# EXPLORE ALL DESTINATIONS
# ==================================================

def show_explore_page():

    st.html("""
    <div class="section-title">
        Explore All Destinations
    </div>

    <div class="section-subtitle">
        Find your next adventure anywhere in the world.
    </div>
    """)

    search = st.text_input(
        "Search a destination",
        placeholder="Enter a city or country...",
        key="destination_search"
    )

    if st.button(
        "Plan This Destination",
        use_container_width=True,
        key="plan_searched_destination"
    ):

        if search.strip():
            select_destination(search.strip())
        else:
            st.warning("Please enter a destination.")

    st.markdown("### Popular Destinations")

    filtered_destinations = POPULAR_DESTINATIONS

    if search.strip():

        filtered_destinations = [
            destination
            for destination in POPULAR_DESTINATIONS
            if search.strip().lower() in (
                destination["city"] + " " + destination["country"]
            ).lower()
        ]

        if not filtered_destinations:

            st.info(
                "No matching popular destination found. "
                "You can still plan your trip using the destination "
                "you entered above."
            )

    for row in range(0, len(filtered_destinations), 4):

        cols = st.columns(4)

        for col_index, col in enumerate(cols):

            index = row + col_index

            if index >= len(filtered_destinations):
                break

            destination = filtered_destinations[index]

            city = destination["city"]
            country = destination["country"]

            image_url = (
                f"https://images.unsplash.com/"
                f"{destination['image']}"
                "?auto=format&fit=crop&w=700&q=80"
            )

            with col:

                st.html(f"""
                <div class="destination-card">
                    <img src="{image_url}">
                    <div class="destination-info">
                        <h3>{city}</h3>
                        <p>{country}</p>
                    </div>
                </div>
                """)

                if st.button(
                    f"Explore {city}",
                    key=f"explore_{city}",
                    use_container_width=True
                ):

                    select_destination(f"{city}, {country}")

    st.markdown("---")

    if st.button("Back to Home", use_container_width=True):

        st.session_state.page = "home"
        st.rerun()


# ==================================================
# AI JOURNEY GENERATION
# ==================================================

def generate_journey(
    departure,
    destination,
    days,
    budget,
    travelers,
    travel_style,
    start_date,
    additional_preferences
):

    if not GROQ_API_KEY:

        st.error(
            "Groq API key is missing. "
            "Please configure GROQ_API_KEY."
        )

        return None

    client = Groq(api_key=GROQ_API_KEY)

    prompt = f"""
You are Musafirly, an intelligent and professional AI travel assistant.

Create a detailed, practical and personalized travel itinerary.

TRAVEL DETAILS:

Departure Location: {departure}
Destination: {destination}
Duration: {days} days
Budget: {budget}
Number of travelers: {travelers}
Travel style: {travel_style}
Travel start date: {start_date}
Additional preferences: {additional_preferences}

REQUIREMENTS:

1. Introduce the destination.
2. Explain the journey from the departure location to the destination.
3. Suggest suitable domestic or international transportation.
4. Include relevant airport or station information.
5. Create a detailed day-by-day itinerary.
6. Include morning, afternoon and evening activities.
7. Suggest popular tourist attractions.
8. Recommend local food and dining experiences.
9. Include local transportation suggestions.
10. Provide estimated accommodation expenses.
11. Provide estimated food expenses.
12. Provide estimated transportation expenses.
13. Include estimated attraction and activity expenses.
14. Give an estimated total budget.
15. Include useful travel tips.
16. Suggest what travelers should pack.
17. Consider the number of travelers and budget.
18. Include practical advice about travel documents and entry
    requirements without claiming visa eligibility is confirmed.

IMPORTANT:

- The destination can be any country or city in the world.
- Do not restrict suggestions to eight popular destinations.
- Do not invent confirmed flight schedules, ticket prices,
  hotel bookings or reservations.
- Clearly label prices and costs as estimates.
- Mention the relevant currencies.
- Make the itinerary realistic and easy to follow.
- Consider the departure location when recommending travel routes.
- Do not assume the traveler is departing from a particular country.

Create a complete and professionally organized travel plan.
"""

    try:

        response = client.chat.completions.create(

            model="openai/gpt-oss-20b",

            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are Musafirly, a professional AI "
                        "travel planning assistant."
                    )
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

        st.error(
            f"Unable to generate your journey. "
            f"Please try again. Error: {str(e)}"
        )

        return None


# ==================================================
# UPDATED TRIP PLANNING PAGE
# ==================================================

def show_planner():

    st.html("""
    <div style="margin-top:25px; margin-bottom:25px;">
        <div class="form-heading">
            Plan Your Smart Journey
        </div>

        <div class="form-description">
            Your next adventure is just a few details away.
            Tell us about your travel preferences and let
            Musafirly create your personalized journey.
        </div>
    </div>
    """)

    left, right = st.columns([0.85, 1.15], gap="large")

    # LEFT SIDE - TRAVEL INTRODUCTION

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

    # RIGHT SIDE - TRAVEL FORM

    with right:

        st.html("""
        <div style="margin-bottom:18px;">
            <div class="form-heading" style="font-size:23px;">
                Your Journey
            </div>

            <div class="form-description">
                Enter your travel details below to get started.
            </div>
        </div>
        """)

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

            col1, col2 = st.columns(2)

            with col1:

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

            with col2:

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

            additional_preferences = st.text_area(
                "Additional preferences",
                placeholder=(
                    "Tell us about your interests, "
                    "food preferences or activities..."
                ),
                height=100
            )

            submitted = st.form_submit_button(
                "Generate My Smart Journey",
                use_container_width=True
            )

        if submitted:

            if not departure.strip():

                st.warning(
                    "Please enter your departure location."
                )

            elif not destination.strip():

                st.warning(
                    "Please enter your destination."
                )

            else:

                with st.spinner(
                    "Musafirly is creating your personalized journey..."
                ):

                    result = generate_journey(
                        departure=departure.strip(),
                        destination=destination.strip(),
                        days=days,
                        budget=budget,
                        travelers=travelers,
                        travel_style=travel_style,
                        start_date=start_date,
                        additional_preferences=additional_preferences
                    )

                if result:

                    st.session_state.travel_result = result

                    st.session_state.trip_data = {
                        "departure": departure.strip(),
                        "destination": destination.strip(),
                        "days": days,
                        "budget": budget,
                        "travelers": travelers,
                        "start_date": str(start_date)
                    }

                    st.session_state.page = "result"

                    st.rerun()

    # BOTTOM FEATURE SECTION

    st.markdown("---")

    st.html("""
    <div style="text-align:center; margin-top:25px; margin-bottom:20px;">

        <div class="section-title" style="font-size:24px;">
            Everything You Need for a Better Journey
        </div>

        <div class="section-subtitle">
            Plan your trip with confidence and make every moment count.
        </div>

    </div>
    """)

    c1, c2, c3 = st.columns(3)

    with c1:

        st.html("""
        <div class="feature-box">
            <h4>Smart Itinerary</h4>
            <p>
                Get a day-by-day travel plan based on your destination
                and personal preferences.
            </p>
        </div>
        """)

    with c2:

        st.html("""
        <div class="feature-box">
            <h4>Budget Planning</h4>
            <p>
                Understand estimated travel expenses and
                organize your journey within your budget.
            </p>
        </div>
        """)

    with c3:

        st.html("""
        <div class="feature-box">
            <h4>Travel Experiences</h4>
            <p>
                Discover attractions, food and activities
                worth exploring at your destination.
            </p>
        </div>
        """)


# ==================================================
# PDF GENERATION
# ==================================================

def generate_pdf(content, departure, destination):

    buffer = io.BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TravelTitle",
        parent=styles["Title"],
        fontSize=22,
        textColor=colors.HexColor("#174e43"),
        spaceAfter=15
    )

    body_style = ParagraphStyle(
        "TravelBody",
        parent=styles["BodyText"],
        fontSize=10,
        leading=16,
        spaceAfter=10
    )

    story = [
        Paragraph("MUSAFIRLY", title_style),

        Paragraph(
            f"Travel Plan: {escape(departure)} to "
            f"{escape(destination)}",
            styles["Heading2"]
        ),

        Spacer(1, 15)
    ]

    for line in content.split("\n"):

        line = line.strip()

        if not line:

            story.append(Spacer(1, 7))

        elif line.startswith("#"):

            heading = line.lstrip("#").strip()

            story.append(
                Paragraph(
                    escape(heading),
                    styles["Heading2"]
                )
            )

        elif line.startswith("**") and line.endswith("**"):

            heading = line.strip("*").strip()

            story.append(
                Paragraph(
                    escape(heading),
                    styles["Heading3"]
                )
            )

        else:

            story.append(
                Paragraph(
                    escape(line),
                    body_style
                )
            )

    story.append(Spacer(1, 25))

    story.append(
        Paragraph(
            "Created with Musafirly - Discover More. Travel Better.",
            styles["Italic"]
        )
    )

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# ==================================================
# TRAVEL RESULT PAGE
# ==================================================

def show_result():

    trip = st.session_state.trip_data

    departure = trip.get(
        "departure",
        "Departure location"
    )

    destination = trip.get(
        "destination",
        "Your Destination"
    )

    result = st.session_state.travel_result

    st.html("""
    <div class="section-title">
        Your Personalized Travel Plan
    </div>

    <div class="section-subtitle">
        Your journey is ready. Explore your personalized itinerary below.
    </div>
    """)

    st.markdown(f"### {departure} to {destination}")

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
        label="Download Travel Plan as PDF",
        data=pdf_file,
        file_name=filename,
        mime="application/pdf",
        use_container_width=True
    )

    if st.button(
        "Plan Your Trip Again",
        use_container_width=True
    ):

        st.session_state.page = "home"
        st.session_state.travel_result = ""
        st.session_state.selected_destination = ""

        st.rerun()


# ==================================================
# FOOTER
# ==================================================

def show_footer():

    st.html("""
    <div class="footer">

        <strong>MUSAFIRLY</strong><br>

        Discover More. Travel Better.<br><br>

        Your journey, intelligently planned.

    </div>
    """)


# ==================================================
# MAIN APPLICATION
# ==================================================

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
