import streamlit as st
from datetime import date, timedelta
import pandas as pd

# =====================================================
# MUSAFIRLY | AI SMART JOURNEY ASSISTANT
# =====================================================

st.set_page_config(
    page_title="Musafirly | Explore Beyond",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# DESTINATION DATA
# =====================================================

DESTINATIONS = {
    "Hunza Valley": {
        "country": "Pakistan",
        "image": "https://images.unsplash.com/photo-1590050752117-23a9d7fc6b6b?w=1200",
        "description": "Experience breathtaking mountain views, turquoise lakes and peaceful valleys.",
        "places": ["Attabad Lake", "Passu Cones", "Baltit Fort", "Eagle's Nest"],
        "daily_cost": 8500,
        "category": "Nature & Mountains"
    },
    "Skardu": {
        "country": "Pakistan",
        "image": "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?w=1200",
        "description": "Discover majestic mountains, beautiful lakes and unforgettable landscapes.",
        "places": ["Shangrila Lake", "Upper Kachura Lake", "Shigar Fort", "Katpana Desert"],
        "daily_cost": 9000,
        "category": "Adventure"
    },
    "Swat Valley": {
        "country": "Pakistan",
        "image": "https://images.unsplash.com/photo-1470770841072-f978cf4d019e?w=1200",
        "description": "Explore lush green valleys, rivers and stunning natural scenery.",
        "places": ["Malam Jabba", "Kalam Valley", "Fizagat Park", "Mahodand Lake"],
        "daily_cost": 6500,
        "category": "Nature"
    },
    "Lahore": {
        "country": "Pakistan",
        "image": "https://images.unsplash.com/photo-1518005020951-eccb494ad742?w=1200",
        "description": "Experience historical architecture, cultural heritage and famous food.",
        "places": ["Badshahi Mosque", "Lahore Fort", "Shalimar Gardens", "Food Street"],
        "daily_cost": 6000,
        "category": "Culture & Heritage"
    },
    "Islamabad": {
        "country": "Pakistan",
        "image": "https://images.unsplash.com/photo-1519501025264-65ba15a82390?w=1200",
        "description": "Enjoy modern city life, beautiful viewpoints and peaceful surroundings.",
        "places": ["Faisal Mosque", "Daman-e-Koh", "Pakistan Monument", "Rawal Lake"],
        "daily_cost": 6000,
        "category": "City & Nature"
    },
    "Murree": {
        "country": "Pakistan",
        "image": "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?w=1200",
        "description": "Escape to refreshing mountain air, pine forests and scenic viewpoints.",
        "places": ["Mall Road", "Kashmir Point", "Pindi Point", "Patriata"],
        "daily_cost": 7000,
        "category": "Relaxation"
    }
}

# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700;800&display=swap');

:root {
    --primary: #6346A5;
    --dark: #29213F;
    --light: #F7F5FC;
    --muted: #858096;
    --accent: #B49AE8;
}

* {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #F8F7FB;
}

.block-container {
    max-width: 1450px;
    padding: 2rem 3rem;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid #EAE6F2;
}

[data-testid="stSidebar"] .block-container {
    padding: 1.5rem 1.2rem;
}

[data-testid="stSidebar"] h2 {
    color: var(--dark);
    font-family: 'Playfair Display', serif;
}

[data-testid="stSidebar"] label {
    color: #514A64;
    font-weight: 600;
    font-size: 13px;
}

/* HERO */

.hero {
    height: 430px;
    border-radius: 25px;
    overflow: hidden;
    background:
        linear-gradient(90deg,
        rgba(25,20,43,0.88) 0%,
        rgba(35,27,58,0.60) 50%,
        rgba(35,27,58,0.12) 100%),
        url("https://images.unsplash.com/photo-1470770841072-f978cf4d019e?auto=format&fit=crop&w=2000&q=90");

    background-size: cover;
    background-position: center;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 55px;
    margin-bottom: 35px;
}

.hero-label {
    color: #D8C7FA;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 4px;
    text-transform: uppercase;
}

.hero h1 {
    color: white;
    font-family: 'Playfair Display', serif;
    font-size: 60px;
    line-height: 1.13;
    margin: 18px 0;
    max-width: 650px;
}

.hero p {
    color: #F0EDF8;
    font-size: 16px;
    max-width: 530px;
    line-height: 1.8;
}

/* HEADINGS */

.section-heading {
    font-family: 'Playfair Display', serif;
    font-size: 32px;
    color: var(--dark);
    margin-bottom: 5px;
}

.section-description {
    color: var(--muted);
    font-size: 14px;
    margin-bottom: 25px;
}

/* DESTINATION CARDS */

.destination-card {
    background: white;
    border-radius: 18px;
    overflow: hidden;
    border: 1px solid #ECE8F3;
    transition: 0.3s ease;
    height: 100%;
}

.destination-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 15px 35px rgba(49,35,80,0.12);
}

.destination-card img {
    width: 100%;
    height: 190px;
    object-fit: cover;
    display: block;
}

.destination-content {
    padding: 17px;
}

.destination-content h3 {
    color: var(--dark);
    font-size: 18px;
    margin: 0 0 8px;
}

.destination-content p {
    color: var(--muted);
    font-size: 13px;
    line-height: 1.6;
}

/* INFORMATION CARDS */

.metric-card {
    background: white;
    border: 1px solid #ECE8F3;
    border-radius: 17px;
    padding: 22px;
    height: 100%;
}

.metric-title {
    color: var(--muted);
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.metric-value {
    color: var(--primary);
    font-size: 27px;
    font-weight: 800;
    margin-top: 9px;
}

/* ITINERARY */

.itinerary-card {
    background: white;
    border: 1px solid #ECE8F3;
    border-radius: 15px;
    padding: 23px;
    margin-bottom: 15px;
    border-left: 4px solid var(--primary);
}

.itinerary-card h3 {
    color: var(--dark);
    font-size: 18px;
}

.itinerary-card p {
    color: #777187;
    font-size: 14px;
    line-height: 1.8;
}

/* BUTTONS */

.stButton > button {
    background: var(--primary);
    color: white;
    border: none;
    border-radius: 10px;
    min-height: 45px;
    font-weight: 700;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #49317F;
    color: white;
}

/* FORM INPUTS */

.stTextInput input,
.stNumberInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    border-radius: 9px;
}

/* FOOTER */

.footer {
    border-top: 1px solid #E9E5F0;
    text-align: center;
    padding: 30px;
    margin-top: 60px;
    color: #938DA1;
    font-size: 12px;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# SIDEBAR - TRAVEL INPUTS
# =====================================================

with st.sidebar:

    st.markdown("""
    <h1 style="font-family:Playfair Display;color:#6346A5;">
        Musafirly
    </h1>
    <p style="color:#858096;font-size:13px;">
        YOUR PERSONAL TRAVEL PLANNER
    </p>
    <hr style="border:1px solid #EEEAF5;">
    """, unsafe_allow_html=True)

    st.markdown("## Plan Your Journey")

    with st.form("travel_form"):

        st.markdown("**Destination Details**")

        destination = st.selectbox(
            "Select destination",
            list(DESTINATIONS.keys())
        )

        start_date = st.date_input(
            "Departure date",
            value=date.today() + timedelta(days=7),
            min_value=date.today()
        )

        days = st.number_input(
            "Trip duration (days)",
            min_value=1,
            max_value=15,
            value=3
        )

        st.markdown("---")
        st.markdown("**Travel Information**")

        travelers = st.number_input(
            "Number of travellers",
            min_value=1,
            max_value=20,
            value=2
        )

        travel_type = st.selectbox(
            "Who are you travelling with?",
            [
                "Family",
                "Friends",
                "Solo",
                "Couple"
            ]
        )

        transport = st.selectbox(
            "Preferred transportation",
            [
                "Car",
                "Bus",
                "Train",
                "Flight"
            ]
        )

        st.markdown("---")
        st.markdown("**Your Preferences**")

        travel_style = st.selectbox(
            "Travel interests",
            [
                "Balanced Experience",
                "Adventure & Exploration",
                "Nature & Relaxation",
                "Culture & History",
                "Food & Shopping"
            ]
        )

        accommodation = st.selectbox(
            "Accommodation preference",
            [
                "Budget Hotel",
                "Standard Hotel",
                "Luxury Hotel",
                "Guest House"
            ]
        )

        budget = st.number_input(
            "Total trip budget (PKR)",
            min_value=5000,
            max_value=5000000,
            value=50000,
            step=5000
        )

        preferences = st.text_area(
            "Additional requirements",
            placeholder="Describe your travel preferences..."
        )

        submitted = st.form_submit_button(
            "GENERATE MY TRAVEL PLAN",
            use_container_width=True
        )


# =====================================================
# MAIN HERO SECTION
# =====================================================

st.markdown("""
<div class="hero">

    <div class="hero-label">
        DISCOVER THE WORLD DIFFERENTLY
    </div>

    <h1>
        Your Journey.<br>
        Your Story.
    </h1>

    <p>
        Explore extraordinary destinations, discover hidden
        experiences and create personalized travel plans
        with your intelligent travel companion.
    </p>

</div>
""", unsafe_allow_html=True)


# =====================================================
# WELCOME SECTION
# =====================================================

st.markdown("""
<div class="section-heading">
    Discover Beautiful Destinations
</div>

<div class="section-description">
    Explore inspiring places and find the perfect destination
    for your next adventure.
</div>
""", unsafe_allow_html=True)


# =====================================================
# DESTINATION GALLERY
# =====================================================

gallery = st.columns(3)

for col, (name, info) in zip(
    gallery,
    list(DESTINATIONS.items())[:3]
):

    with col:

        st.markdown(f"""
        <div class="destination-card">

            <img src="{info['image']}">

            <div class="destination-content">

                <h3>{name}</h3>

                <p>{info['description']}</p>

                <span style="
                    color:#6346A5;
                    font-size:11px;
                    font-weight:700;
                    letter-spacing:1px;">
                    {info['category'].upper()}
                </span>

            </div>

        </div>
        """, unsafe_allow_html=True)


st.write("")

gallery2 = st.columns(3)

for col, (name, info) in zip(
    gallery2,
    list(DESTINATIONS.items())[3:]
):

    with col:

        st.markdown(f"""
        <div class="destination-card">

            <img src="{info['image']}">

            <div class="destination-content">

                <h3>{name}</h3>

                <p>{info['description']}</p>

                <span style="
                    color:#6346A5;
                    font-size:11px;
                    font-weight:700;
                    letter-spacing:1px;">
                    {info['category'].upper()}
                </span>

            </div>

        </div>
        """, unsafe_allow_html=True)


# =====================================================
# TRAVEL PLAN GENERATION
# =====================================================

st.write("")
st.markdown("---")

st.markdown("""
<div class="section-heading">
    Your Personalized Travel Experience
</div>

<div class="section-description">
    Your travel details are used to prepare a suggested
    itinerary and estimated budget.
</div>
""", unsafe_allow_html=True)


if submitted:

    info = DESTINATIONS[destination]

    places = info["places"]

    # Organize places based on travel preferences

    if travel_style == "Adventure & Exploration":
        places = places[1:] + places[:1]

    elif travel_style == "Nature & Relaxation":
        places = places[-1:] + places[:-1]

    elif travel_style == "Culture & History":
        places = places[2:] + places[:2]

    # Estimated budget

    estimated_cost = (
        info["daily_cost"] * days * travelers
    )

    # Display trip overview

    st.success("Your travel plan has been generated.")

    st.markdown("### Trip Overview")

    c1, c2, c3, c4 = st.columns(4)

    metrics = [
        ("DESTINATION", destination),
        ("DURATION", f"{days} Days"),
        ("TRAVELLERS", str(travelers)),
        ("TRAVEL TYPE", travel_type)
    ]

    for col, (title, value) in zip(
        [c1, c2, c3, c4], metrics
    ):

        with col:

            st.markdown(f"""
            <div class="metric-card">

                <div class="metric-title">{title}</div>

                <div class="metric-value"
                style="font-size:19px;">
                    {value}
                </div>

            </div>
            """, unsafe_allow_html=True)


    # Destination image

    st.write("")

    st.image(
        info["image"],
        use_container_width=True
    )

    st.markdown(f"## Exploring {destination}")

    st.write(info["description"])

    st.write(
        f"**Departure:** {start_date.strftime('%d %B %Y')}"
    )

    st.write(f"**Transportation:** {transport}")

    st.write(f"**Accommodation:** {accommodation}")

    st.write(f"**Travel interests:** {travel_style}")

    if preferences:
        st.write(f"**Additional requirements:** {preferences}")


    # =================================================
    # DAY BY DAY ITINERARY
    # =================================================

    st.markdown("---")

    st.markdown("## Your Day-by-Day Itinerary")

    for i in range(int(days)):

        current_date = start_date + timedelta(days=i)

        first_place = places[i % len(places)]

        second_place = places[(i + 1) % len(places)]

        third_place = places[(i + 2) % len(places)]

        st.markdown(f"""
        <div class="itinerary-card">

            <h3>
                Day {i+1} | {current_date.strftime('%A, %d %B')}
            </h3>

            <p>
                <b>Morning</b><br>
                Explore {first_place} and enjoy the surrounding
                scenery.
            </p>

            <p>
                <b>Afternoon</b><br>
                Visit {second_place} and discover local
                attractions and experiences.
            </p>

            <p>
                <b>Evening</b><br>
                Spend time at {third_place}, enjoy local food
                and relax.
            </p>

        </div>
        """, unsafe_allow_html=True)


    # =================================================
    # BUDGET ESTIMATION
    # =================================================

    st.markdown("---")

    st.markdown("## Estimated Travel Budget")

    # Illustrative allocation

    transport_cost = estimated_cost * 0.25
    accommodation_cost = estimated_cost * 0.35
    food_cost = estimated_cost * 0.20
    activities_cost = estimated_cost * 0.20

    budget_data = pd.DataFrame({
        "Expense": [
            "Transportation",
            "Accommodation",
            "Food",
            "Activities"
        ],
        "Estimated Cost (PKR)": [
            transport_cost,
            accommodation_cost,
            food_cost,
            activities_cost
        ]
    })

    b1, b2 = st.columns([1, 1])

    with b1:

        st.markdown("""
        <div class="metric-card">
            <div class="metric-title">YOUR TOTAL BUDGET</div>
        </div>
        """, unsafe_allow_html=True)

        st.metric(
            "Available Budget",
            f"PKR {budget:,.0f}"
        )

        st.metric(
            "Estimated Expenses",
            f"PKR {estimated_cost:,.0f}"
        )

        st.metric(
            "Remaining Budget",
            f"PKR {budget - estimated_cost:,.0f}"
        )

    with b2:

        st.markdown("### Expense Distribution")

        st.bar_chart(
            budget_data.set_index("Expense")
        )

    if estimated_cost > budget:

        st.warning(
            "Your estimated travel expenses are higher than "
            "your available budget. Consider changing your "
            "trip duration or accommodation preference."
        )

    else:

        st.success(
            "Your budget currently covers the illustrative "
            "estimated travel expenses."
        )

    st.caption(
        "All expense figures are illustrative estimates, "
        "not live quotations. Confirm actual prices before booking."
    )


    # =================================================
    # PLACES TO VISIT
    # =================================================

    st.markdown("---")

    st.markdown("## Recommended Places to Explore")

    place_columns = st.columns(2)

    for i, place in enumerate(info["places"]):

        with place_columns[i % 2]:

            st.markdown(f"""
            <div class="metric-card"
            style="margin-bottom:12px;">

                <div style="
                    color:#6346A5;
                    font-size:11px;
                    font-weight:700;">
                    RECOMMENDED LOCATION
                </div>

                <h3 style="
                    color:#29213F;
                    margin-top:8px;">
                    {place}
                </h3>

            </div>
            """, unsafe_allow_html=True)


    # =================================================
    # DOWNLOADABLE TRAVEL PLAN
    # =================================================

    st.markdown("---")

    st.markdown("## Save Your Travel Plan")

    plan_text = f"""
MUSAFIRLY - YOUR TRAVEL PLAN

Destination: {destination}
Departure Date: {start_date}
Duration: {days} days
Travellers: {travelers}
Travel Type: {travel_type}
Transportation: {transport}
Accommodation: {accommodation}
Travel Interests: {travel_style}

TOTAL BUDGET: PKR {budget:,}
ESTIMATED COST: PKR {estimated_cost:,}

RECOMMENDED PLACES:
{chr(10).join(info['places'])}

DAILY ITINERARY:
"""

    for i in range(int(days)):

        plan_text += (
            f"\nDay {i+1}: "
            f"{places[i % len(places)]}, "
            f"{places[(i+1) % len(places)]}, "
            f"{places[(i+2) % len(places)]}"
        )

    st.download_button(
        label="DOWNLOAD YOUR TRAVEL PLAN",
        data=plan_text,
        file_name="Musafirly_Travel_Plan.txt",
        mime="text/plain",
        use_container_width=True
    )


else:

    st.markdown("""
    <div class="metric-card">

        <h3 style="color:#6346A5;">
            Start Planning Your Next Journey
        </h3>

        <p style="color:#858096;line-height:1.8;">

            Use the travel planner in the sidebar to enter
            your destination, travel dates, budget and preferences.

            Musafirly will organize your information into a
            structured travel plan with suggested destinations,
            daily activities and estimated expenses.

        </p>

    </div>
    """, unsafe_allow_html=True)


# =====================================================
# FOOTER
# =====================================================

st.markdown("""
<div class="footer">

    <h3 style="
        font-family:'Playfair Display';
        color:#6346A5;">
        MUSAFIRLY
    </h3>

    Explore Beyond Ordinary.

    <br><br>

    AI Smart Journey Assistant

</div>
""", unsafe_allow_html=True)
