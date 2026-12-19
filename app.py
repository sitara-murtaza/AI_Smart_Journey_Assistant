
import os
import streamlit as st
from groq import Groq
from dotenv import load_dotenv
from datetime import date, timedelta

# ==========================================
# 1. CONFIGURATION
# ==========================================

load_dotenv()

st.set_page_config(
    page_title="SCAPIA | AI Smart Journey Assistant",
    page_icon="🌍",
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
# 2. SESSION STATE
# ==========================================

if "page" not in st.session_state:
    st.session_state.page = "Home"

if "travel_result" not in st.session_state:
    st.session_state.travel_result = None


def navigate(page):
    st.session_state.page = page


# ==========================================
# 3. CUSTOM CSS
# ==========================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');

* {
    font-family: 'Poppins', sans-serif;
}

.stApp {
    background: #FFFFFF;
}

.block-container {
    max-width: 1250px;
    padding-top: 1rem;
    padding-bottom: 3rem;
}

header {
    visibility: hidden;
    height: 0;
}

footer {
    visibility: hidden;
}

.nav-logo {
    font-size: 27px;
    font-weight: 800;
    color: #173F36;
    letter-spacing: 2px;
}

.hero {
    height: 440px;
    border-radius: 14px;
    background:
    linear-gradient(
        90deg,
        rgba(0,0,0,0.60),
        rgba(0,0,0,0.10)
    ),
    url("https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?w=1600");

    background-position: center;
    background-size: cover;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 45px;
    margin-top: 15px;
}

.hero h1 {
    color: white;
    font-size: 46px;
    font-weight: 700;
    line-height: 1.2;
}

.hero p {
    color: white;
    font-size: 15px;
    max-width: 480px;
    line-height: 1.8;
}

.section-title {
    color: #173F36;
    font-size: 30px;
    font-weight: 700;
}

.section-subtitle {
    color: #858585;
    font-size: 13px;
    line-height: 1.8;
}

.service-card {
    background: #F7F9F7;
    border-radius: 12px;
    padding: 22px 15px;
    min-height: 180px;
}

.service-icon {
    font-size: 30px;
}

.service-card h3 {
    font-size: 16px;
    color: #173F36;
}

.service-card p {
    font-size: 12px;
    color: #777777;
    line-height: 1.7;
}

.destination-card {
    background: #F8FAF9;
    border-radius: 12px;
    padding: 12px;
}

.destination-card h3 {
    color: #173F36;
    font-size: 17px;
}

.destination-card p {
    color: #777777;
    font-size: 12px;
    line-height: 1.7;
}

.form-heading {
    text-align: center;
    font-size: 32px;
    color: #173F36;
    font-weight: 700;
}

.form-subtitle {
    text-align: center;
    color: #888888;
    font-size: 13px;
    margin-bottom: 25px;
}

div[data-testid="stForm"] {
    background: #F8FAF9;
    border: 1px solid #E5EBE7;
    border-radius: 15px;
    padding: 25px;
}

.stButton > button,
.stFormSubmitButton > button {
    background: #173F36;
    color: white;
    border: none;
    border-radius: 7px;
    height: 45px;
    font-weight: 600;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #28634F;
    color: white;
}

.footer {
    text-align: center;
    color: #888888;
    padding: 30px 10px;
    border-top: 1px solid #EEEEEE;
    margin-top: 50px;
    font-size: 12px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 4. NAVIGATION BAR
# ==========================================

logo, nav1, nav2, nav3, nav4, nav5 = st.columns(
    [2, 1, 1, 1, 1, 1]
)

with logo:
    st.markdown(
        '<div class="nav-logo">SCAPIA 🌍</div>',
        unsafe_allow_html=True
    )

with nav1:
    if st.button("Home", key="nav_home", use_container_width=True):
        navigate("Home")

with nav2:
    if st.button("Destinations", key="nav_dest", use_container_width=True):
        navigate("Destinations")

with nav3:
    if st.button("Trip Planner", key="nav_plan", use_container_width=True):
        navigate("Trip Planner")

with nav4:
    if st.button("About Us", key="nav_about", use_container_width=True):
        navigate("About Us")

with nav5:
    if st.button("Contact", key="nav_contact", use_container_width=True):
        navigate("Contact")

st.divider()


# ==========================================
# 5. DESTINATION DATA
# ==========================================

destinations = [
    {
        "name": "Hunza Valley",
        "country": "Pakistan",
        "description": "Explore beautiful mountains, peaceful valleys and breathtaking landscapes.",
        "image": "https://images.unsplash.com/photo-1590077428593-a55bb07c4665?w=700"
    },
    {
        "name": "Bali",
        "country": "Indonesia",
        "description": "Discover tropical beaches, green landscapes and beautiful culture.",
        "image": "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=700"
    },
    {
        "name": "Switzerland",
        "country": "Europe",
        "description": "Enjoy amazing mountains, lakes and unforgettable scenery.",
        "image": "https://images.unsplash.com/photo-1531366936337-7c912a4589a7?w=700"
    },
    {
        "name": "Maldives",
        "country": "Indian Ocean",
        "description": "Relax beside crystal-clear water and beautiful tropical beaches.",
        "image": "https://images.unsplash.com/photo-1514282401047-d79a71a590e8?w=700"
    },
    {
        "name": "Istanbul",
        "country": "Turkey",
        "description": "Experience historical architecture, local food and rich culture.",
        "image": "https://images.unsplash.com/photo-1524231757912-21f4fe3a7200?w=700"
    },
    {
        "name": "Dubai",
        "country": "UAE",
        "description": "Explore modern attractions, shopping and desert adventures.",
        "image": "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?w=700"
    }
]


# ==========================================
# 6. DESTINATION DISPLAY FUNCTION
# ==========================================

def show_destinations():

    st.markdown(
        '<div class="section-title">Explore Popular Destinations</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="section-subtitle">Discover amazing places and find inspiration for your next adventure.</p>',
        unsafe_allow_html=True
    )

    cols = st.columns(3)

    for index, destination in enumerate(destinations):

        with cols[index % 3]:

            st.image(
                destination["image"],
                use_container_width=True
            )

            st.markdown(
                f"""
                <div class="destination-card">

                    <h3>{destination["name"]}</h3>

                    <p>📍 {destination["country"]}</p>

                    <p>{destination["description"]}</p>

                </div>
                """,
                unsafe_allow_html=True
            )

            if st.button(
                f"Plan a Trip to {destination['name']}",
                key=f"destination_{index}",
                use_container_width=True
            ):

                st.session_state.selected_destination = destination["name"]
                navigate("Trip Planner")


# ==========================================
# 7. GROQ AI FUNCTION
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

    You are an intelligent AI Smart Journey Assistant.

    Create personalized and practical travel itineraries.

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

    Create a personalized travel plan.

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

    - Personalize the journey according to interests.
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


# ==========================================
# 8. TRIP PLANNER PAGE
# ==========================================

def trip_planner():

    st.markdown(
        '<div class="form-heading">Plan Your Perfect Journey ✈️</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="form-subtitle">Share your travel preferences and let our AI create your personalized journey.</div>',
        unsafe_allow_html=True
    )

    selected = st.session_state.get("selected_destination", "")

    with st.form("journey_form"):

        col1, col2 = st.columns(2)

        with col1:

            origin = st.text_input(
                "Starting Location",
                placeholder="e.g. Faisalabad, Pakistan"
            )

            destination = st.text_input(
                "Destination",
                value=selected,
                placeholder="e.g. Hunza, Pakistan"
            )

            start_date = st.date_input(
                "Travel Start Date",
                value=date.today(),
                min_value=date.today()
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

        st.markdown("### ❤️ Your Interests")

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
            "✨ Generate My Smart Journey",
            use_container_width=True
        )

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

        else:

            with st.spinner(
                "🌍 AI is preparing your personalized journey..."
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

                    st.session_state.travel_result = result

                    st.success(
                        "Your personalized journey is ready!"
                    )

                except Exception as e:

                    st.error(
                        f"Something went wrong: {str(e)}"
                    )

    if st.session_state.travel_result:

        st.divider()

        st.markdown(
            '<div class="section-title">🧳 Your Smart Travel Plan</div>',
            unsafe_allow_html=True
        )

        st.markdown(st.session_state.travel_result)

        st.download_button(
            label="📥 Download Your Travel Plan",
            data=st.session_state.travel_result,
            file_name="my_smart_journey.md",
            mime="text/markdown",
            use_container_width=True
        )

        if st.button("Create Another Journey"):

            st.session_state.travel_result = None
            st.rerun()


# ==========================================
# 9. HOME PAGE
# ==========================================

if st.session_state.page == "Home":

    st.markdown("""
    <div class="hero">

        <h1>
            Let's Explore<br>
            Destinations You've<br>
            Only Imagined.
        </h1>

        <p>
            Explore new horizons, experience new cultures,
            and create unforgettable memories with your
            personal AI travel assistant.
        </p>

    </div>
    """, unsafe_allow_html=True)

    st.write("")

    if st.button(
        "✈️ Start Planning Your Journey",
        use_container_width=True
    ):

        navigate("Trip Planner")

    st.write("")

    st.markdown(
        '<div class="section-title">Your Journey, Our Services</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="section-subtitle">Everything you need for a smooth and memorable travel experience.</p>',
        unsafe_allow_html=True
    )

    services = [
        (
            "✈️",
            "Flight Planning",
            "Discover convenient travel routes and transportation suggestions."
        ),
        (
            "🏨",
            "Accommodation",
            "Get accommodation recommendations according to your budget."
        ),
        (
            "🧳",
            "Personalized Tours",
            "Enjoy customized itineraries based on your travel interests."
        ),
        (
            "🛂",
            "Travel Assistance",
            "Receive helpful travel preparation and destination guidance."
        )
    ]

    cols = st.columns(4)

    for col, service in zip(cols, services):

        with col:

            st.markdown(
                f"""
                <div class="service-card">

                    <div class="service-icon">
                        {service[0]}
                    </div>

                    <h3>{service[1]}</h3>

                    <p>{service[2]}</p>

                </div>
                """,
                unsafe_allow_html=True
            )

    st.write("")
    st.write("")

    st.markdown(
        '<div class="section-title">Discover Amazing Destinations</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="section-subtitle">Find inspiration for your next adventure around the world.</p>',
        unsafe_allow_html=True
    )

    cols = st.columns(3)

    for index, destination in enumerate(destinations[:3]):

        with cols[index]:

            st.image(
                destination["image"],
                use_container_width=True
            )

            st.subheader(destination["name"])

            st.caption(destination["country"])

            st.write(destination["description"])

            if st.button(
                "Explore Destination",
                key=f"home_destination_{index}",
                use_container_width=True
            ):

                st.session_state.selected_destination = destination["name"]
                navigate("Trip Planner")

    st.write("")

    if st.button(
        "Explore All Destinations",
        use_container_width=True
    ):

        navigate("Destinations")


# ==========================================
# 10. DESTINATIONS PAGE
# ==========================================

elif st.session_state.page == "Destinations":

    st.markdown(
        '<div class="section-title">Explore the World 🌍</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="section-subtitle">Discover destinations and start planning your next adventure.</p>',
        unsafe_allow_html=True
    )

    show_destinations()


# ==========================================
# 11. TRIP PLANNER PAGE
# ==========================================

elif st.session_state.page == "Trip Planner":

    trip_planner()


# ==========================================
# 12. ABOUT US PAGE
# ==========================================

elif st.session_state.page == "About Us":

    st.markdown(
        '<div class="section-title">About SCAPIA</div>',
        unsafe_allow_html=True
    )

    st.image(
        "https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?w=1400",
        use_container_width=True
    )

    st.markdown("""
    ### Making Travel Planning Smarter

    SCAPIA is an AI-powered travel planning assistant
    designed to make journey planning easier and more
    personalized.

    Our platform helps travelers create customized
    itineraries based on their destinations, budgets,
    interests, travel dates and preferences.

    ### Our Mission

    To make travel planning simple, convenient and
    accessible through intelligent technology.

    ### What We Offer

    - Personalized AI travel itineraries.
    - Budget-conscious travel recommendations.
    - Destination inspiration.
    - Day-by-day journey planning.
    - Downloadable travel plans.
    """)

    if st.button("Plan Your Journey"):

        navigate("Trip Planner")


# ==========================================
# 13. CONTACT PAGE
# ==========================================

elif st.session_state.page == "Contact":

    st.markdown(
        '<div class="section-title">Contact Us</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="section-subtitle">Have a question or suggestion? Send us a message.</p>',
        unsafe_allow_html=True
    )

    with st.form("contact_form"):

        name = st.text_input("Your Name")

        email = st.text_input("Your Email")

        subject = st.text_input("Subject")

        message = st.text_area("Your Message")

        contact_submit = st.form_submit_button(
            "Send Message",
            use_container_width=True
        )

        if contact_submit:

            if not name.strip() or not email.strip() or not message.strip():

                st.warning("Please complete all required fields.")

            elif "@" not in email or "." not in email:

                st.warning("Please enter a valid email address.")

            else:

                st.success(
                    "Thank you for contacting SCAPIA! "
                    "Your message has been received in this session."
                )


# ==========================================
# 14. FOOTER
# ==========================================

st.markdown("""
<div class="footer">

    <h3 style="color:#173F36;">SCAPIA 🌍</h3>

    Explore More. Travel Better. Create Memories.

    <br><br>

    AI Smart Journey Assistant | Powered by Groq AI

    <br><br>

    © 2026 SCAPIA. All Rights Reserved.

</div>
""", unsafe_allow_html=True)
