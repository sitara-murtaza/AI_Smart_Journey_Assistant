import streamlit as st
from datetime import date, timedelta

# ==========================================
# MUSAFIRLY - AI SMART JOURNEY ASSISTANT
# ==========================================

st.set_page_config(
    page_title="Musafirly | Smart Journey Assistant",
    page_icon="✈️",
    layout="wide"
)

# ---------------- CSS THEME ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@600;700&display=swap');

.stApp {
    background: linear-gradient(135deg, #fbfaff, #f2edff, #ffffff);
    font-family: 'DM Sans', sans-serif;
    color: #242039;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
}

[data-testid="stSidebar"] {
    background: #ffffff;
    border-right: 1px solid #eee8ff;
}

.hero {
    padding: 65px 45px;
    border-radius: 25px;
    color: white;
    background:
    linear-gradient(90deg, rgba(31,19,61,.88), rgba(51,30,92,.35)),
    url("https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=2000&q=85")
    center/cover;
    margin-bottom: 30px;
}

.hero h1 {
    font-family: 'Playfair Display', serif;
    font-size: 55px;
    color: white;
}

.hero p {
    font-size: 18px;
    color: #f4efff;
}

.section-title {
    font-family: 'Playfair Display', serif;
    color: #38236f;
    font-size: 30px;
    margin-top: 25px;
}

.info-card {
    background: white;
    border: 1px solid #eee8ff;
    border-radius: 18px;
    padding: 20px;
    box-shadow: 0 7px 24px rgba(56,35,111,.06);
}

.day-card {
    background: white;
    border-left: 5px solid #8b6be0;
    border-radius: 13px;
    padding: 18px;
    margin: 12px 0;
    box-shadow: 0 5px 18px rgba(56,35,111,.05);
}

.day-card h4 {
    color: #4a2d8c;
}

.stButton button {
    background: linear-gradient(90deg,#7651ce,#5636a5);
    color: white;
    border: none;
    border-radius: 12px;
    font-weight: bold;
    padding: 12px;
}

.stButton button:hover {
    background: #43277f;
    color: white;
}

.footer {
    text-align: center;
    color: #928ba4;
    padding: 30px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- DESTINATIONS ----------------

destinations = {
    "Hunza, Pakistan": {
        "image": "https://images.unsplash.com/photo-1590050752117-23a9d7fc6b6b?auto=format&fit=crop&w=900&q=85",
        "description": "Mountains, lakes and peaceful valleys",
        "places": [
            "Attabad Lake",
            "Passu Cones",
            "Baltit Fort",
            "Eagle's Nest Viewpoint"
        ],
        "daily": 8500
    },

    "Skardu, Pakistan": {
        "image": "https://images.unsplash.com/photo-1589308078059-be1415eab4c3?auto=format&fit=crop&w=900&q=85",
        "description": "Beautiful landscapes and alpine lakes",
        "places": [
            "Shangrila Resort",
            "Upper Kachura Lake",
            "Shigar Fort",
            "Katpana Cold Desert"
        ],
        "daily": 9000
    },

    "Swat, Pakistan": {
        "image": "https://images.unsplash.com/photo-1511497584788-876760111969?auto=format&fit=crop&w=900&q=85",
        "description": "Green valleys and flowing rivers",
        "places": [
            "Malam Jabba",
            "Fizagat Park",
            "Swat Museum",
            "Kalam Valley"
        ],
        "daily": 6500
    },

    "Lahore, Pakistan": {
        "image": "https://images.unsplash.com/photo-1582972236019-ea4af5ffe587?auto=format&fit=crop&w=900&q=85",
        "description": "History, culture and delicious food",
        "places": [
            "Badshahi Mosque",
            "Lahore Fort",
            "Shalimar Gardens",
            "Food Street"
        ],
        "daily": 6000
    },

    "Islamabad, Pakistan": {
        "image": "https://images.unsplash.com/photo-1590766940553-5e1b1c7c4f4a?auto=format&fit=crop&w=900&q=85",
        "description": "A peaceful capital surrounded by hills",
        "places": [
            "Faisal Mosque",
            "Daman-e-Koh",
            "Pakistan Monument",
            "Rawal Lake"
        ],
        "daily": 6000
    },

    "Murree, Pakistan": {
        "image": "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=900&q=85",
        "description": "Pine forests and cool mountain air",
        "places": [
            "Mall Road",
            "Pindi Point",
            "Kashmir Point",
            "Patriata"
        ],
        "daily": 7000
    }
}


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown("## ✈️ Musafirly")
    st.caption("Your journey, thoughtfully planned.")

    st.markdown("---")

    st.markdown("### 🧭 Plan Your Trip")

    destination = st.selectbox(
        "Choose Destination",
        list(destinations.keys())
    )

    days = st.slider(
        "Number of Days",
        1, 10, 3
    )

    travel_style = st.selectbox(
        "Travel Style",
        [
            "Balanced",
            "Adventure",
            "Relaxation",
            "Culture & Food"
        ]
    )

    budget = st.number_input(
        "Total Budget (PKR)",
        min_value=5000,
        max_value=2000000,
        value=50000,
        step=5000
    )

    travelers = st.number_input(
        "Number of Travellers",
        min_value=1,
        max_value=20,
        value=2
    )

    start_date = st.date_input(
        "Travel Start Date",
        value=date.today() + timedelta(days=7)
    )

    preferences = st.text_area(
        "Additional Preferences",
        placeholder="Tell us what you would like to experience..."
    )

    generate = st.button(
        "✨ Create My Journey",
        use_container_width=True
    )


# ---------------- HERO SECTION ----------------

st.markdown("""
<div class="hero">
    <p style="letter-spacing:3px;">DISCOVER • EXPLORE • EXPERIENCE</p>

    <h1>Every Journey<br>Has a Story.</h1>

    <p>
        Meet Musafirly — your smart travel companion.
        Discover beautiful destinations, plan your journey
        and manage your travel budget effortlessly.
    </p>
</div>
""", unsafe_allow_html=True)


# ---------------- DESTINATION GALLERY ----------------

st.markdown(
    '<div class="section-title">Find Your Next Escape 🌍</div>',
    unsafe_allow_html=True
)

st.write("Explore beautiful destinations and discover your next adventure.")

columns = st.columns(3)

for column, (name, info) in zip(
    columns,
    list(destinations.items())[:3]
):

    with column:

        st.image(
            info["image"],
            use_container_width=True
        )

        st.markdown(
            f"""
            <h4 style="color:#38236f;">{name}</h4>
            <p style="color:#77718a;">{info["description"]}</p>
            """,
            unsafe_allow_html=True
        )


st.markdown("---")

st.markdown(
    '<div class="section-title">Your Travel Plan 🧳</div>',
    unsafe_allow_html=True
)

st.write(
    "Enter your travel details in the sidebar to create your personalized journey."
)


# ---------------- GENERATE ITINERARY ----------------

if generate:

    info = destinations[destination]

    places = info["places"]

    if travel_style == "Adventure":
        places = places[1:] + places[:1]

    elif travel_style == "Relaxation":
        places = places[-1:] + places[:-1]

    elif travel_style == "Culture & Food":
        places = places[2:] + places[:2]

    estimated_cost = info["daily"] * days * travelers

    st.success(
        f"Your journey to {destination} is ready! 🎉"
    )

    # Trip summary

    col1, col2, col3 = st.columns(3)

    col1.metric("Trip Duration", f"{days} Days")
    col2.metric("Travellers", travelers)
    col3.metric(
        "Estimated Cost",
        f"PKR {estimated_cost:,}"
    )

    st.image(
        info["image"],
        use_container_width=True
    )

    st.markdown(
        f"### 🌿 Welcome to {destination.split(',')[0]}"
    )

    st.write(f"**Travel Style:** {travel_style}")

    st.write(
        f"**Starting Date:** {start_date.strftime('%d %B %Y')}"
    )

    if preferences:
        st.write(f"**Your Preferences:** {preferences}")

    # Daily itinerary

    st.markdown("### 🗓️ Your Day-by-Day Itinerary")

    for day in range(days):

        place = places[day % len(places)]

        next_place = places[(day + 1) % len(places)]

        current_date = start_date + timedelta(days=day)

        if travel_style == "Adventure":

            activity = (
                f"Explore {place}, enjoy outdoor activities "
                f"and discover {next_place}."
            )

        elif travel_style == "Relaxation":

            activity = (
                f"Enjoy a peaceful morning at {place}, "
                f"take beautiful photographs and visit {next_place}."
            )

        elif travel_style == "Culture & Food":

            activity = (
                f"Discover local culture and history at {place}, "
                f"then explore food and traditions near {next_place}."
            )

        else:

            activity = (
                f"Start your day at {place}, enjoy local food "
                f"and explore {next_place}."
            )

        st.markdown(
            f"""
            <div class="day-card">
                <h4>Day {day + 1} · {current_date.strftime('%A, %d %b')}</h4>
                {activity}
            </div>
            """,
            unsafe_allow_html=True
        )

    # Budget section

    st.markdown("### 💰 Budget Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Your Budget",
        f"PKR {budget:,}"
    )

    col2.metric(
        "Estimated Expenses",
        f"PKR {estimated_cost:,}"
    )

    col3.metric(
        "Budget Difference",
        f"PKR {budget - estimated_cost:,}"
    )

    if estimated_cost > budget:

        st.warning(
            "Your estimated expenses exceed your budget. "
            "Consider adjusting your trip duration or travel plans."
        )

    else:

        st.success(
            "Your budget is sufficient according to this sample estimate!"
        )

    st.caption(
        "Note: These are illustrative estimates, not live travel prices. "
        "Actual costs may vary."
    )

    # Places to visit

    st.markdown("### 📍 Must-Visit Places")

    for place in info["places"]:

        st.write(f"📌 {place}")


else:

    st.markdown("""
    <div class="info-card">

        <h3 style="color:#5636a5;">
            ✨ Your Next Adventure Starts Here!
        </h3>

        <p>
            Select your destination, set your budget,
            choose your travel preferences and let
            Musafirly organize your journey.
        </p>

        <p>
            Your journey. Your choices. Your Musafirly.
        </p>

    </div>
    """, unsafe_allow_html=True)


# ---------------- FOOTER ----------------

st.markdown("""
<div class="footer">
    ✈️ Musafirly — Your Smart Journey Companion
    <br><br>
    Discover More. Travel Better.
</div>
""", unsafe_allow_html=True)
