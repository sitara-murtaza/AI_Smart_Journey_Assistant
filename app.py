
import json
from datetime import date, timedelta

import streamlit as st

from config.settings import settings
from agents.orchestrator import LeadOrchestrator
from services.weather_service import get_weather
from services.maps_service import geocode
from utils.validators import validate_trip_input
from utils.storage import save_trip, list_saved_trips, load_trip
from utils.pdf_generator import create_trip_pdf


st.set_page_config(
    page_title="Musafirly | AI Smart Journey Assistant",
    page_icon=None,
    layout="wide"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.block-container {
    padding-top: 1rem;
    max-width: 1240px;
}

header[data-testid="stHeader"] {
    background: rgba(255,255,255,0);
}

.brand {
    font-size: 1.35rem;
    font-weight: 800;
    letter-spacing: -.8px;
    color: #17251f;
}

.navline {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: .2rem 0 1rem;
    border-bottom: 1px solid #eee;
}

.navlinks {
    font-size: .82rem;
    color: #68716d;
    word-spacing: 18px;
}

.hero {
    height: 360px;
    border-radius: 16px;
    background:
    linear-gradient(90deg, rgba(7,20,17,.55), rgba(7,20,17,.12)),
    url('https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1800&q=85')
    center 48% / cover;

    display: flex;
    align-items: flex-end;
    padding: 34px;
    color: white;
    margin: 14px 0 34px;
}

.hero h1 {
    font-size: clamp(2rem, 4vw, 3.2rem);
    line-height: 1.06;
    max-width: 620px;
    font-weight: 600;
    letter-spacing: -1.8px;
    margin: 0;
}

.hero p {
    font-size: .95rem;
    max-width: 330px;
    margin: 0 0 6px auto;
    color: #f4f6f4;
}

.section-title {
    font-size: 1.65rem;
    line-height: 1.25;
    letter-spacing: -.7px;
    color: #1c2923;
    font-weight: 600;
}

.muted {
    color: #78827d;
    font-size: .88rem;
}

.service-card {
    padding: 13px 2px 8px;
    border-top: 1px solid #e8ebe8;
}

.service-icon {
    font-size: 1.4rem;
    margin-bottom: 12px;
}

.service-title {
    font-weight: 700;
    color: #25332d;
    font-size: .95rem;
}

.service-desc {
    font-size: .78rem;
    color: #89918d;
    line-height: 1.5;
}

.stButton > button {
    border-radius: 8px;
    border: 1px solid #20382c;
    background: #20382c;
    color: white;
    padding: .55rem 1rem;
}

.stButton > button:hover {
    background: #315341;
    color: white;
    border-color: #315341;
}

div[data-testid="stMetric"] {
    background: #f6f8f5;
    padding: 14px;
    border-radius: 12px;
    border: 1px solid #edf0ed;
}

div[data-testid="stTabs"] button {
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)


# Navigation
st.markdown("""
<div class="navline">
    <div class="brand">MUSAFIRLY.</div>

    <div class="navlinks">
        Discover&nbsp;&nbsp;
        Plan a trip&nbsp;&nbsp;
        My journeys&nbsp;&nbsp;
        About
    </div>

    <div style="font-size:.8rem;color:#64716a">
        EN
    </div>
</div>

<div class="hero">
    <h1>
        Let's explore<br>
        destinations you've<br>
        only imagined.
    </h1>

    <p>
        Explore new horizons, experience new cultures,
        and create lasting memories.
    </p>
</div>
""", unsafe_allow_html=True)


# Introduction
left, right = st.columns([1.25, .75], vertical_alignment="center")

with left:
    st.markdown("""
    <div class="section-title">
        Step into your gateway<br>
        to smooth, stress-free,<br>
        and seamless travel
    </div>
    """, unsafe_allow_html=True)

with right:
    st.markdown("""
    <p class="muted">
        Thoughtful planning, practical budgets,
        and personalized experiences — all in one place.
    </p>
    """, unsafe_allow_html=True)


# Services
services = st.columns(4)

service_data = [
    (
        "01",
        "Trip Planning",
        "A day-wise itinerary shaped around your interests."
    ),
    (
        "02",
        "Budget Guidance",
        "Understand your costs and keep spending on track."
    ),
    (
        "03",
        "Smart Discovery",
        "Explore attractions and useful destination insights."
    ),
    (
        "04",
        "Travel Preparation",
        "Get organized with a practical travel checklist."
    )
]

for col, (number, title, description) in zip(services, service_data):
    with col:
        st.markdown(f"""
        <div class="service-card">
            <div class="service-icon">{number}</div>
            <div class="service-title">{title}</div>
            <div class="service-desc">{description}</div>
        </div>
        """, unsafe_allow_html=True)


st.markdown("---")

st.markdown("""
<div class="section-title">
    Discover your next journey
</div>

<div class="muted">
    Tell Musafirly what you have in mind.
    Our travel agents will bring the details together.
</div>
""", unsafe_allow_html=True)

st.write("")


# Application tabs
tabs = st.tabs([
    "Plan Your Trip",
    "My Itinerary",
    "Budget Analysis",
    "Destination Research",
    "Alternatives",
    "Map and Weather",
    "Travel Checklist",
    "AI Travel Chat"
])


# --------------------------------------------------
# TAB 1: TRIP PLANNER
# --------------------------------------------------

with tabs[0]:

    st.subheader("Create Your Personalized Journey")

    with st.form("trip_form"):

        col1, col2 = st.columns(2)

        with col1:

            origin = st.text_input(
                "Starting Location",
                placeholder="e.g. Lahore, Pakistan"
            )

            destination = st.text_input(
                "Destination",
                placeholder="e.g. Hunza, Pakistan"
            )

            start_date = st.date_input(
                "Travel Start Date",
                value=date.today() + timedelta(days=14),
                min_value=date.today()
            )

            end_date = st.date_input(
                "Travel End Date",
                value=date.today() + timedelta(days=18),
                min_value=date.today()
            )

            travelers = st.number_input(
                "Number of Travelers",
                min_value=1,
                max_value=30,
                value=2
            )

            budget = st.number_input(
                "Total Trip Budget",
                min_value=1.0,
                value=150000.0,
                step=5000.0
            )

            currency = st.selectbox(
                "Currency",
                ["PKR", "USD", "EUR", "GBP", "INR", "AED"]
            )

        with col2:

            style = st.selectbox(
                "Travel Style",
                [
                    "budget",
                    "standard",
                    "luxury",
                    "adventure",
                    "family",
                    "cultural",
                    "relaxing"
                ]
            )

            transport = st.selectbox(
                "Preferred Transportation",
                [
                    "No preference",
                    "Car",
                    "Bus",
                    "Train",
                    "Flight",
                    "Public transport"
                ]
            )

            accommodation = st.selectbox(
                "Accommodation Preference",
                [
                    "No preference",
                    "Hotel",
                    "Guesthouse",
                    "Hostel",
                    "Resort",
                    "Apartment"
                ]
            )

            interests = st.text_input(
                "Interests and Activities",
                placeholder="Nature, food, history, hiking..."
            )

            dietary = st.text_input(
                "Dietary or Accessibility Preferences",
                placeholder="Vegetarian, wheelchair access..."
            )

            additional = st.text_area(
                "Additional Requirements",
                placeholder="Anything else your travel assistant should know?"
            )

        submitted = st.form_submit_button(
            "Build My Journey",
            use_container_width=True
        )

    if submitted:

        trip = {
            "origin": origin,
            "destination": destination,
            "start_date": str(start_date),
            "end_date": str(end_date),
            "travelers": int(travelers),
            "budget": float(budget),
            "currency": currency,
            "travel_style": style,
            "transportation": transport,
            "accommodation": accommodation,
            "interests": interests,
            "dietary_accessibility": dietary,
            "additional_requirements": additional
        }

        errors = validate_trip_input(trip)

        if errors:

            for error in errors:
                st.error(error)

        elif not settings.groq_api_key:

            st.error(
                "Groq API key is missing. "
                "Add GROQ_API_KEY to your .env file or Streamlit Secrets."
            )

        else:

            progress = st.progress(
                0,
                text="Preparing your travel plan..."
            )

            status = st.empty()

            try:

                orchestrator = LeadOrchestrator()

                def update(name, index):

                    progress.progress(
                        index / 7,
                        text=f"Working: {name}"
                    )

                    status.info(
                        f"Agent {index}/7: {name}"
                    )

                result = orchestrator.create_plan(
                    trip,
                    progress_callback=update
                )

                st.session_state["trip_result"] = result
                st.session_state["trip_input"] = trip

                trip_id = save_trip(result, trip)

                progress.progress(
                    1.0,
                    text="Your journey is ready."
                )

                status.success(
                    f"Plan created and saved locally. ID: {trip_id}"
                )

            except Exception as exc:

                st.error(
                    f"Planning could not be completed: {exc}"
                )


# --------------------------------------------------
# TAB 2: MY ITINERARY
# --------------------------------------------------

with tabs[1]:

    result = st.session_state.get("trip_result")

    if result:

        final = result.get("final_plan", {})

        st.subheader(
            final.get(
                "trip_title",
                "Your Travel Itinerary"
            )
        )

        st.markdown(
            final.get("overview", "")
        )

        for day in final.get("itinerary", []):

            with st.expander(
                f"Day {day.get('day', '?')} | "
                f"{day.get('date', '')} | "
                f"{day.get('theme', 'Explore')}",
                expanded=True
            ):

                for item in day.get("activities", []):

                    st.markdown(
                        f"**{item.get('time', 'Flexible')} — "
                        f"{item.get('activity', 'Activity')}**"
                    )

                    st.write(
                        item.get("details", "")
                    )

                    if item.get("location"):
                        st.caption(
                            f"Location: {item['location']}"
                        )

                if day.get("notes"):
                    st.info(day["notes"])

        st.markdown("### Planning Assumptions")

        for assumption in final.get("assumptions", []):
            st.write(f"- {assumption}")

        st.markdown("### Individual Agent Reports")

        for name, report in result.get(
            "agent_reports", {}
        ).items():

            with st.expander(
                name.replace("_", " ").title()
            ):

                st.json(report)

        col1, col2, col3 = st.columns(3)

        with col1:

            st.download_button(
                "Download JSON",
                json.dumps(
                    result,
                    indent=2,
                    ensure_ascii=False
                ),
                "musafirly_trip.json",
                "application/json"
            )

        with col2:

            pdf = create_trip_pdf(result)

            st.download_button(
                "Download PDF",
                pdf,
                "musafirly_trip.pdf",
                "application/pdf"
            )

        with col3:

            if st.button("Regenerate Itinerary"):

                st.session_state.pop(
                    "trip_result",
                    None
                )

                st.info(
                    "Update your preferences and generate the trip again."
                )

    else:

        st.info(
            "Your itinerary will appear here after you generate a trip."
        )

        saved = list_saved_trips()

        if saved:

            st.markdown("### Previously Saved Trips")

            for item in saved:

                if st.button(
                    f"Open {item['destination']} | {item['saved_at']}",
                    key=item["id"]
                ):

                    loaded = load_trip(item["id"])

                    if loaded:

                        st.session_state["trip_result"] = loaded["result"]

                        st.session_state["trip_input"] = loaded["input"]

                        st.rerun()


# --------------------------------------------------
# TAB 3: BUDGET ANALYSIS
# --------------------------------------------------

with tabs[2]:

    result = st.session_state.get("trip_result")

    if result:

        budget_report = result.get(
            "agent_reports", {}
        ).get("budget_validator", {})

        trip = st.session_state["trip_input"]

        st.subheader("Your Budget at a Glance")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Estimated Total",
            f"{budget_report.get('total_estimated_cost', 0):,.0f} {trip['currency']}"
        )

        col2.metric(
            "Available Budget",
            f"{trip['budget']:,.0f} {trip['currency']}"
        )

        col3.metric(
            "Remaining / Deficit",
            f"{budget_report.get('remaining_budget', 0):,.0f} {trip['currency']}"
        )

        st.write(
            "**Budget Status:**",
            budget_report.get(
                "budget_status",
                "Not available"
            )
        )

        breakdown = budget_report.get(
            "expense_breakdown",
            {}
        )

        if breakdown:
            st.bar_chart(breakdown)

        st.markdown("### Cost-Saving Suggestions")

        for suggestion in budget_report.get(
            "cost_saving_suggestions",
            []
        ):

            st.write(f"- {suggestion}")

        st.caption(
            "All costs are planning estimates, not live quotes or confirmed booking prices."
        )

    else:

        st.info(
            "Generate a trip to see its budget analysis."
        )


# --------------------------------------------------
# TAB 4: DESTINATION RESEARCH
# --------------------------------------------------

with tabs[3]:

    result = st.session_state.get("trip_result")

    if result:

        research = result.get(
            "agent_reports", {}
        ).get("travel_research", {})

        st.subheader(
            research.get(
                "destination",
                "Destination Research"
            )
        )

        st.write(
            research.get(
                "destination_overview",
                ""
            )
        )

        sections = [
            "attractions_and_experiences",
            "cultural_considerations",
            "practical_travel_information"
        ]

        for section in sections:

            st.markdown(
                f"### {section.replace('_', ' ').title()}"
            )

            for item in research.get(section, []):
                st.write(f"- {item}")

        st.markdown("### Source References")

        references = research.get(
            "source_references",
            []
        )

        if references:

            for ref in references:

                st.markdown(
                    f"- [{ref.get('title', 'Source')}]"
                    f"({ref.get('url', '#')})"
                )

        else:

            st.caption(
                "No live research sources were returned. "
                "Verify destination information independently."
            )

    else:

        st.info(
            "Generate a trip to see destination research."
        )


# --------------------------------------------------
# TAB 5: ALTERNATIVE DESTINATIONS
# --------------------------------------------------

with tabs[4]:

    result = st.session_state.get("trip_result")

    if result:

        alternatives = result.get(
            "agent_reports", {}
        ).get("alternatives", {})

        st.subheader(
            "Other Ways to Make This Journey Yours"
        )

        for alt in alternatives.get(
            "alternative_destinations",
            []
        ):

            st.markdown(
                f"**{alt.get('name', 'Alternative')}**"
            )

            st.write(
                alt.get("reason", "")
            )

            st.write(
                "Advantages:",
                alt.get("advantages", [])
            )

            st.write(
                "Considerations:",
                alt.get("disadvantages", [])
            )

        st.markdown("### Alternative Activities")

        for item in alternatives.get(
            "alternative_activities",
            []
        ):

            st.write(f"- {item}")

        st.caption(
            "No alternative is described as cheaper unless supported by price information."
        )

    else:

        st.info(
            "Generate a trip to see alternative destinations."
        )


# --------------------------------------------------
# TAB 6: MAP AND WEATHER
# --------------------------------------------------

with tabs[5]:

    trip = st.session_state.get("trip_input")

    if trip:

        st.subheader("Location and Weather")

        location = (
            geocode(trip["destination"])
            if settings.maps_enabled
            else None
        )

        if location:

            st.map([
                {
                    "lat": location["latitude"],
                    "lon": location["longitude"]
                }
            ])

            st.caption(
                f"Map marker: {location['name']}"
            )

        else:

            st.info(
                "Location lookup is unavailable or disabled. "
                "Map coordinates have not been guessed."
            )

        if settings.open_meteo_enabled:

            weather = get_weather(
                trip["destination"],
                trip["start_date"],
                trip["end_date"]
            )

            if weather.get("available"):

                st.write(
                    "**Forecast Source:** Open-Meteo"
                )

                st.dataframe(
                    weather.get("daily", []),
                    use_container_width=True
                )

                st.caption(
                    weather.get("note", "")
                )

            else:

                st.warning(
                    weather.get(
                        "message",
                        "Forecast unavailable for these dates."
                    )
                )

        else:

            st.info(
                "Weather integration is disabled."
            )

    else:

        st.info(
            "Generate a trip to load location and weather information."
        )


# --------------------------------------------------
# TAB 7: TRAVEL CHECKLIST
# --------------------------------------------------

with tabs[6]:

    result = st.session_state.get("trip_result")

    if result:

        checklist = result.get(
            "agent_reports", {}
        ).get("travel_safety", {})

        st.subheader("Before You Go")

        for i, item in enumerate(
            checklist.get("preparation_checklist", [])
        ):

            st.checkbox(
                item,
                key=f"check_{i}"
            )

        st.markdown(
            "### General Safety Recommendations"
        )

        for item in checklist.get(
            "general_safety_recommendations",
            []
        ):

            st.write(f"- {item}")

        st.markdown(
            "### Verify Through Official Sources"
        )

        for item in checklist.get(
            "official_verification_items",
            []
        ):

            st.write(f"- {item}")

    else:

        st.info(
            "Generate a trip to create your preparation checklist."
        )


# --------------------------------------------------
# TAB 8: AI TRAVEL CHAT
# --------------------------------------------------

with tabs[7]:

    st.subheader("Ask Your Travel Assistant")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    question = st.chat_input(
        "Ask about your trip, budget, packing, or destination..."
    )

    if question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        if not settings.groq_api_key:

            answer = (
                "Add your Groq API key to enable AI chat."
            )

        else:

            try:

                from services.groq_service import chat_completion

                context = st.session_state.get(
                    "trip_result",
                    {}
                )

                answer = chat_completion(
                    [
                        {
                            "role": "system",
                            "content": (
                                "You are Musafirly, a careful travel assistant. "
                                "Distinguish estimates from verified facts. "
                                "Never invent live prices, weather, routes, "
                                "opening hours or citations. "
                                "Use the trip context when provided."
                            )
                        },
                        {
                            "role": "user",
                            "content": (
                                f"Trip context: "
                                f"{json.dumps(context, ensure_ascii=False)[:12000]}"
                                f"\n\nQuestion: {question}"
                            )
                        }
                    ],
                    temperature=0.4
                )

            except Exception as exc:

                answer = (
                    f"Chat service unavailable: {exc}"
                )

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer
        })

        st.rerun()


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("---")

st.caption(
    "MUSAFIRLY | Plan thoughtfully. Travel meaningfully. "
    "Verify travel information before booking."
)
