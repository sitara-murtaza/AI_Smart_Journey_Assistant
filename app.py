import json
from datetime import date, timedelta
from pathlib import Path

import streamlit as st

from config.settings import settings
from agents.orchestrator import LeadOrchestrator
from services.weather_service import get_weather
from services.maps_service import geocode
from utils.validators import validate_trip_input
from utils.storage import save_trip, list_saved_trips, load_trip
from utils.pdf_generator import create_trip_pdf

st.set_page_config(page_title="Musafirly | Smart Journey Assistant", page_icon="✈️", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.block-container {padding-top:1rem; max-width:1240px;}
header[data-testid="stHeader"] {background:rgba(255,255,255,0);}
.brand {font-size:1.35rem;font-weight:800;letter-spacing:-.8px;color:#17251f;}
.navline {display:flex;align-items:center;justify-content:space-between;padding:.2rem 0 1rem;border-bottom:1px solid #eee;}
.navlinks {font-size:.82rem;color:#68716d;word-spacing:18px;}
.hero {height:360px;border-radius:16px;background:
linear-gradient(90deg,rgba(7,20,17,.55),rgba(7,20,17,.12)),
url('https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=1800&q=85') center 48%/cover;
display:flex;align-items:flex-end;padding:34px;color:white;margin:14px 0 34px;}
.hero h1 {font-size:clamp(2rem,4vw,3.2rem);line-height:1.06;max-width:620px;font-weight:600;letter-spacing:-1.8px;margin:0;}
.hero p {font-size:.95rem;max-width:330px;margin:0 0 6px auto;color:#f4f6f4;}
.section-title {font-size:1.65rem;line-height:1.25;letter-spacing:-.7px;color:#1c2923;font-weight:600;}
.muted {color:#78827d;font-size:.88rem;}
.service-card {padding:13px 2px 8px;border-top:1px solid #e8ebe8;}
.service-icon {font-size:1.4rem;margin-bottom:12px;}
.service-title {font-weight:700;color:#25332d;font-size:.95rem;}
.service-desc {font-size:.78rem;color:#89918d;line-height:1.5;}
.destination {border-radius:13px;overflow:hidden;background:#f4f6f3;border:1px solid #edf0ed;}
.destination img {width:100%;height:190px;object-fit:cover;display:block;}
.destination-body {padding:15px;}
div[data-testid="stMetric"] {background:#f6f8f5;padding:14px;border-radius:12px;border:1px solid #edf0ed;}
.stButton>button {border-radius:8px;border:1px solid #20382c;background:#20382c;color:white;padding:.55rem 1rem;}
.stButton>button:hover {background:#315341;color:white;border-color:#315341;}
div[data-testid="stTabs"] button {font-weight:600;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="navline">
  <div class="brand">MUSAFIRLY<span style="color:#8da393">.</span></div>
  <div class="navlinks">Discover&nbsp;&nbsp; Plan a trip&nbsp;&nbsp; My journeys&nbsp;&nbsp; About</div>
  <div style="font-size:.8rem;color:#64716a">◎ &nbsp; EN</div>
</div>
<div class="hero">
  <h1>Let’s explore<br>destinations you’ve<br>only imagined.</h1>
  <p>Explore new horizons, experience new cultures, and create lasting memories.</p>
</div>
""", unsafe_allow_html=True)

left, right = st.columns([1.25, .75], vertical_alignment="center")
with left:
    st.markdown('<div class="section-title">Step into your gateway<br>to smooth, stress-free,<br>and seamless travel</div>', unsafe_allow_html=True)
with right:
    st.markdown('<p class="muted">Thoughtful planning, practical budgets, and personalized experiences — all in one place.</p>', unsafe_allow_html=True)

services = st.columns(4)
service_data = [
    ("✈", "Trip planning", "A day-wise itinerary shaped around your interests."),
    ("▦", "Budget guidance", "Understand your costs and keep spending on track."),
    ("⌖", "Smart discovery", "Explore attractions and useful destination insights."),
    ("▣", "Travel preparation", "Get organized with a practical travel checklist."),
]
for col, (icon, title, desc) in zip(services, service_data):
    with col:
        st.markdown(f'<div class="service-card"><div class="service-icon">{icon}</div><div class="service-title">{title}</div><div class="service-desc">{desc}</div></div>', unsafe_allow_html=True)

st.markdown("---")
discover_left, discover_right = st.columns([0.8, 1.8], vertical_alignment="center")
with discover_left:
    st.markdown('<div class="section-title">Discover our<br>handpicked<br>destinations</div><p class="muted">Find a little inspiration for the journey you want to take next.</p>', unsafe_allow_html=True)
with discover_right:
    d1, d2, d3 = st.columns(3)
    cards = [
        (d1, "Bali, Indonesia", "Coastlines, culture and tropical escapes.", "https://images.unsplash.com/photo-1537996194471-e657df975ab4?auto=format&fit=crop&w=700&q=80"),
        (d2, "Swiss Alps", "Mountain scenery and peaceful villages.", "https://images.unsplash.com/photo-1531366936337-7c912a4589a7?auto=format&fit=crop&w=700&q=80"),
        (d3, "Kyoto, Japan", "Historic streets, gardens and traditions.", "https://images.unsplash.com/photo-1493976040374-85c8e12f0c0e?auto=format&fit=crop&w=700&q=80"),
    ]
    for col, title, description, image_url in cards:
        with col:
            st.markdown(f'<div class="destination"><img src="{image_url}" alt="{title}"><div class="destination-body"><b>{title}</b><div class="service-desc">{description}</div></div></div>', unsafe_allow_html=True)

st.markdown("---")
st.markdown('<div class="section-title">Plan your next journey</div><div class="muted">Tell Musafirly what you have in mind. Our travel agents will bring the details together.</div>', unsafe_allow_html=True)
st.write("")

tabs = st.tabs(["Plan your trip", "My itinerary", "Budget analysis", "Destination research", "Alternatives", "Map & weather", "Travel checklist", "AI travel chat"])

with tabs[0]:
    st.subheader("Create your personalized journey")
    with st.form("trip_form"):
        c1, c2 = st.columns(2)
        with c1:
            origin = st.text_input("Starting location", placeholder="e.g. Lahore, Pakistan")
            destination = st.text_input("Destination", placeholder="e.g. Hunza, Pakistan")
            start_date = st.date_input("Travel start date", value=date.today() + timedelta(days=14), min_value=date.today())
            end_date = st.date_input("Travel end date", value=date.today() + timedelta(days=18), min_value=date.today())
            travelers = st.number_input("Number of travelers", min_value=1, max_value=30, value=2)
            budget = st.number_input("Total trip budget", min_value=1.0, value=150000.0, step=5000.0)
            currency = st.selectbox("Currency", ["PKR", "USD", "EUR", "GBP", "INR", "AED"])
        with c2:
            style = st.selectbox("Travel style", ["budget", "standard", "luxury", "adventure", "family", "cultural", "relaxing"])
            transport = st.selectbox("Preferred transportation", ["No preference", "Car", "Bus", "Train", "Flight", "Public transport"])
            accommodation = st.selectbox("Accommodation preference", ["No preference", "Hotel", "Guesthouse", "Hostel", "Resort", "Apartment"])
            interests = st.text_input("Interests and activities", placeholder="Nature, food, history, hiking...")
            dietary = st.text_input("Dietary or accessibility preferences", placeholder="Vegetarian, wheelchair access...")
            additional = st.text_area("Additional requirements", placeholder="Anything else your travel assistant should know?")
        submitted = st.form_submit_button("✦ Build my journey", use_container_width=True)

    if submitted:
        trip = {
            "origin": origin, "destination": destination,
            "start_date": str(start_date), "end_date": str(end_date),
            "travelers": int(travelers), "budget": float(budget), "currency": currency,
            "travel_style": style, "transportation": transport,
            "accommodation": accommodation, "interests": interests,
            "dietary_accessibility": dietary, "additional_requirements": additional,
        }
        errors = validate_trip_input(trip)
        if errors:
            for err in errors: st.error(err)
        elif not settings.groq_api_key:
            st.error("Groq API key is missing. Add GROQ_API_KEY to .env or Streamlit Secrets, then restart the app.")
        else:
            progress = st.progress(0, text="Preparing your travel brief...")
            status = st.empty()
            try:
                orchestrator = LeadOrchestrator()
                def update(name, index):
                    progress.progress(index / 7, text=f"Working: {name}")
                    status.info(f"Agent {index}/7 · {name}")
                result = orchestrator.create_plan(trip, progress_callback=update)
                st.session_state["trip_result"] = result
                st.session_state["trip_input"] = trip
                trip_id = save_trip(result, trip)
                progress.progress(1.0, text="Your journey is ready.")
                status.success(f"Plan created and saved locally (ID: {trip_id}).")
            except Exception as exc:
                st.error(f"Planning could not be completed: {exc}")

with tabs[1]:
    result = st.session_state.get("trip_result")
    if result:
        st.subheader(result.get("final_plan", {}).get("trip_title", "Your travel itinerary"))
        final = result.get("final_plan", {})
        st.markdown(final.get("overview", ""))
        for day in final.get("itinerary", []):
            with st.expander(f"Day {day.get('day', '?')} · {day.get('date', '')} · {day.get('theme', 'Explore')}", expanded=True):
                for item in day.get("activities", []):
                    st.markdown(f"**{item.get('time', 'Flexible')} — {item.get('activity', 'Activity')}**")
                    st.write(item.get("details", ""))
                    if item.get("location"): st.caption(f"Location: {item['location']}")
                if day.get("notes"): st.info(day["notes"])
        st.markdown("#### Planning assumptions")
        for assumption in final.get("assumptions", []): st.write(f"• {assumption}")
        st.markdown("#### Individual agent reports")
        for name, report in result.get("agent_reports", {}).items():
            with st.expander(name.replace("_", " ").title()):
                st.json(report)
        c1, c2, c3 = st.columns(3)
        with c1:
            st.download_button("Download JSON", json.dumps(result, indent=2, ensure_ascii=False), "musafirly_trip.json", "application/json")
        with c2:
            pdf = create_trip_pdf(result)
            st.download_button("Download PDF", pdf, "musafirly_trip.pdf", "application/pdf")
        with c3:
            if st.button("Regenerate itinerary"):
                st.session_state.pop("trip_result", None)
                st.info("Update your preferences in Plan your trip and build again.")
    else:
        st.info("Your itinerary will appear here after you generate a trip.")
        saved = list_saved_trips()
        if saved:
            st.markdown("**Previously saved trips**")
            for item in saved:
                if st.button(f"Open {item['destination']} · {item['saved_at']}", key=item["id"]):
                    loaded = load_trip(item["id"])
                    if loaded:
                        st.session_state["trip_result"] = loaded["result"]
                        st.session_state["trip_input"] = loaded["input"]
                        st.rerun()

with tabs[2]:
    result = st.session_state.get("trip_result")
    if result:
        budget_report = result.get("agent_reports", {}).get("budget_validator", {})
        st.subheader("Your budget at a glance")
        a, b, c = st.columns(3)
        a.metric("Estimated total", f"{budget_report.get('total_estimated_cost', 0):,.0f} {st.session_state['trip_input']['currency']}")
        b.metric("Available budget", f"{st.session_state['trip_input']['budget']:,.0f} {st.session_state['trip_input']['currency']}")
        remaining = budget_report.get("remaining_budget", 0)
        c.metric("Remaining / deficit", f"{remaining:,.0f} {st.session_state['trip_input']['currency']}")
        st.write("**Budget status:**", budget_report.get("budget_status", "Not available"))
        breakdown = budget_report.get("expense_breakdown", {})
        if breakdown:
            st.bar_chart({"Estimated cost": breakdown})
        st.write("**Cost-saving suggestions**")
        for suggestion in budget_report.get("cost_saving_suggestions", []): st.write(f"• {suggestion}")
        st.caption("All costs are planning estimates, not live quotes or confirmed booking prices.")
    else: st.info("Generate a trip to see its budget analysis.")

with tabs[3]:
    result = st.session_state.get("trip_result")
    if result:
        research = result.get("agent_reports", {}).get("travel_research", {})
        st.subheader(research.get("destination", "Destination research"))
        st.write(research.get("destination_overview", ""))
        for section in ["attractions_and_experiences", "cultural_considerations", "practical_travel_information"]:
            st.markdown("#### " + section.replace("_", " ").title())
            for item in research.get(section, []): st.write(f"• {item}")
        st.markdown("#### Source references")
        refs = research.get("source_references", [])
        if refs:
            for ref in refs: st.markdown(f"- [{ref.get('title','Source')}]({ref.get('url','#')})")
        else: st.caption("No live research sources were returned. Treat the guidance as general AI-generated information and verify it.")
    else: st.info("Generate a trip to see destination research.")

with tabs[4]:
    result = st.session_state.get("trip_result")
    if result:
        alternatives = result.get("agent_reports", {}).get("alternatives", {})
        st.subheader("Other ways to make this journey yours")
        for alt in alternatives.get("alternative_destinations", []):
            st.markdown(f"**{alt.get('name','Alternative')}** — {alt.get('reason','')}")
            st.write("Advantages:", alt.get("advantages", []))
            st.write("Considerations:", alt.get("disadvantages", []))
        st.markdown("#### Alternative activities")
        for item in alternatives.get("alternative_activities", []): st.write(f"• {item}")
        st.caption("No alternative is described as cheaper unless supported by price information.")
    else: st.info("Generate a trip to see alternatives.")

with tabs[5]:
    trip = st.session_state.get("trip_input")
    if trip:
        st.subheader("Location and weather")
        location = geocode(trip["destination"]) if settings.maps_enabled else None
        if location:
            st.map([{"lat": location["latitude"], "lon": location["longitude"]}])
            st.caption(f"Map marker: {location['name']} · Coordinates from OpenStreetMap Nominatim.")
        else:
            st.info("Location lookup is unavailable or disabled. Map coordinates have not been guessed.")
        if settings.open_meteo_enabled:
            weather = get_weather(trip["destination"], trip["start_date"], trip["end_date"])
            if weather.get("available"):
                st.write(f"**Forecast source:** Open-Meteo · {weather.get('note','')}")
                st.dataframe(weather.get("daily", []), use_container_width=True)
            else: st.warning(weather.get("message", "Forecast unavailable for these dates."))
        else: st.info("Weather integration is disabled in configuration.")
    else: st.info("Generate a trip to load location and weather information.")

with tabs[6]:
    result = st.session_state.get("trip_result")
    if result:
        checklist = result.get("agent_reports", {}).get("travel_safety", {})
        st.subheader("Before you go")
        for i, item in enumerate(checklist.get("preparation_checklist", [])):
            st.checkbox(item, key=f"check_{i}")
        st.markdown("#### General safety recommendations")
        for item in checklist.get("general_safety_recommendations", []): st.write(f"• {item}")
        st.markdown("#### Verify through official sources")
        for item in checklist.get("official_verification_items", []): st.write(f"• {item}")
    else: st.info("Generate a trip to create your preparation checklist.")

with tabs[7]:
    st.subheader("Ask your travel assistant")
    if "chat_history" not in st.session_state: st.session_state.chat_history = []
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]): st.markdown(message["content"])
    question = st.chat_input("Ask about your trip, budget, packing, or destination...")
    if question:
        st.session_state.chat_history.append({"role": "user", "content": question})
        if not settings.groq_api_key:
            answer = "Add your Groq API key to enable AI chat."
        else:
            try:
                from services.groq_service import chat_completion
                context = st.session_state.get("trip_result", {})
                answer = chat_completion(
                    [{"role":"system","content":"You are Musafirly, a careful travel assistant. Distinguish estimates from verified facts. Never invent live prices, weather, routes, opening hours or citations. Use the trip context when provided."},
                     {"role":"user","content":f"Trip context: {json.dumps(context, ensure_ascii=False)[:12000]}\n\nQuestion: {question}"}],
                    temperature=0.4
                )
            except Exception as exc: answer = f"Chat service unavailable: {exc}"
        st.session_state.chat_history.append({"role":"assistant","content":answer})
        st.rerun()

st.markdown("---")
st.caption("MUSAFIRLY · Plan thoughtfully. Travel meaningfully. Estimates and general guidance should be independently verified.")
