
import os
import json
import re
import streamlit as st
import pandas as pd

from groq import Groq
from dotenv import load_dotenv
from datetime import date, timedelta

load_dotenv()

# =====================================================
# 1. CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Musafirly | AI Smart Journey Assistant",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="collapsed"
)

GROQ_MODEL = "openai/gpt-oss-20b"

FOREST = "#173F35"
GREEN = "#2F7656"
SAGE = "#E5EEE5"
CREAM = "#F7F6EF"
TEXT = "#25372D"
MUTED = "#68786D"

BACKGROUND_IMAGE = (
    "https://images.unsplash.com/"
    "photo-1470770841072-f978cf4d019e"
    "?auto=format&fit=crop&w=2400&q=90"
)

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except (KeyError, FileNotFoundError):
        api_key = None


# =====================================================
# 2. PROFESSIONAL CUSTOM CSS
# =====================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@500;600;700&display=swap');

:root {
    --forest: #173F35;
    --green: #2F7656;
    --cream: #F7F6EF;
    --sage: #E5EEE5;
    --text: #25372D;
    --muted: #68786D;
}

/* GLOBAL */

html, body, .stApp {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background:
        linear-gradient(
            rgba(10, 27, 21, 0.48),
            rgba(10, 27, 21, 0.48)
        ),
        url("https://images.unsplash.com/photo-1470770841072-f978cf4d019e?auto=format&fit=crop&w=2400&q=90")
        center center / cover fixed !important;
}

[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"] {
    background: transparent !important;
}

.block-container {
    max-width: 1250px;
    padding-top: 1rem;
    padding-bottom: 4rem;
}

#MainMenu, footer {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: transparent !important;
}

/* NAVIGATION */

.navbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 15px 3px 22px;
    margin-bottom: 30px;
    border-bottom: 1px solid rgba(255,255,255,.3);
}

.brand {
    color: white;
    font-size: 25px;
    font-weight: 800;
    letter-spacing: 3px;
    text-shadow: 0 2px 8px rgba(0,0,0,.5);
}

.nav-right {
    color: white;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-shadow: 0 2px 8px rgba(0,0,0,.5);
}

/* HERO */

.hero {
    width: 100%;
    min-height: 350px;
    border-radius: 20px;
    margin-bottom: 40px;

    background:
        linear-gradient(
            90deg,
            rgba(10,30,22,.72),
            rgba(10,30,22,.12)
        ),
        url("https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=2000&q=90");

    background-size: cover;
    background-position: center;

    box-shadow: 0 18px 45px rgba(0,0,0,.3);

    display: flex;
    align-items: end;
    padding: 35px;
}

.hero-content h1 {
    color: white;
    font-family: 'Playfair Display', serif;
    font-size: 42px;
    margin-bottom: 8px;
    text-shadow: 0 2px 8px rgba(0,0,0,.5);
}

.hero-content p {
    color: white;
    font-size: 15px;
    max-width: 600px;
    line-height: 1.8;
    text-shadow: 0 2px 8px rgba(0,0,0,.5);
}

/* SECTION HEADINGS */

.section-title {
    color: white;
    font-family: 'Playfair Display', serif;
    font-size: 32px;
    font-weight: 700;
    text-shadow: 0 2px 8px rgba(0,0,0,.5);
    margin-bottom: 5px;
}

.section-description {
    color: white;
    font-size: 14px;
    margin-bottom: 22px;
    text-shadow: 0 2px 8px rgba(0,0,0,.5);
}

.subheading {
    color: white;
    font-size: 16px;
    font-weight: 700;
    margin: 8px 0 18px;
}

/* INPUT FORM */

[data-testid="stForm"] {
    background:
        linear-gradient(
            rgba(13, 39, 29, .94),
            rgba(13, 39, 29, .94)
        ),
        url("https://images.unsplash.com/photo-1441974231531-c6227db76b6e?auto=format&fit=crop&w=1800&q=85")
        center / cover;

    border: 1px solid rgba(255,255,255,.22) !important;
    border-radius: 18px !important;
    padding: 27px !important;
    box-shadow: 0 15px 40px rgba(0,0,0,.25);
}

.stTextInput label,
.stTextArea label,
.stNumberInput label,
.stDateInput label,
.stSelectbox label,
.stMultiSelect label,
.stSlider label {
    color: white !important;
    font-weight: 600 !important;
    font-size: 13px !important;
}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea,
div[data-baseweb="select"] > div {
    background: #FFFFFF !important;
    color: #25372D !important;
    border-radius: 9px !important;
    border: 1px solid #CBD8CE !important;
}

.stMultiSelect [data-baseweb="tag"] {
    background: #DCEBDD !important;
}

.stMultiSelect [data-baseweb="tag"] span {
    color: #173F35 !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus,
.stNumberInput input:focus {
    border-color: #75A78A !important;
    box-shadow: 0 0 0 1px #75A78A !important;
}

/* FORM DIVIDERS */

[data-testid="stForm"] hr {
    border-color: rgba(255,255,255,.20) !important;
    margin: 25px 0;
}

/* BUTTONS */

.stButton > button,
.stFormSubmitButton > button {
    background: #2F7656 !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    min-height: 46px;
    font-weight: 700 !important;
    transition: .3s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #245C43 !important;
    transform: translateY(-2px);
}

/* =================================================
   OUTPUT CONTAINERS - SOLID IVORY BACKGROUND
================================================= */

/* All bordered result containers */

[data-testid="stVerticalBlockBorderWrapper"] {
    background: #F7F6EF !important;
    background-color: #F7F6EF !important;

    border: 1px solid #D8DFD2 !important;
    border-radius: 16px !important;

    padding: 20px !important;

    box-shadow: 0 8px 25px rgba(0,0,0,.15) !important;

    backdrop-filter: none !important;
    -webkit-backdrop-filter: none !important;
}

/* Solid inner backgrounds */

[data-testid="stVerticalBlockBorderWrapper"] > div {
    background-color: #F7F6EF !important;
}

/* OUTPUT HEADINGS */

[data-testid="stVerticalBlockBorderWrapper"] h1,
[data-testid="stVerticalBlockBorderWrapper"] h2,
[data-testid="stVerticalBlockBorderWrapper"] h3,
[data-testid="stVerticalBlockBorderWrapper"] h4 {
    color: #173F35 !important;
    font-family: 'Playfair Display', serif !important;
    font-weight: 700 !important;
}

/* OUTPUT TEXT */

[data-testid="stVerticalBlockBorderWrapper"] p,
[data-testid="stVerticalBlockBorderWrapper"] li,
[data-testid="stVerticalBlockBorderWrapper"] span,
[data-testid="stVerticalBlockBorderWrapper"] label {
    color: #25372D !important;
    line-height: 1.75 !important;
}

/* OUTPUT CAPTIONS */

[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stCaptionContainer"],
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stCaptionContainer"] p {
    color: #68786D !important;
}

/* OUTPUT DIVIDERS */

[data-testid="stVerticalBlockBorderWrapper"] hr {
    border-color: #D5DED3 !important;
}

/* METRIC CARDS */

[data-testid="stMetric"] {
    background: #E6EEE5 !important;
    border: 1px solid #CFDCCF !important;
    border-radius: 12px !important;
    padding: 16px !important;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    color: #627568 !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"] {
    color: #173F35 !important;
    font-weight: 700 !important;
}

[data-testid="stMetricDelta"] {
    color: #2F7656 !important;
}

/* DATAFRAME */

[data-testid="stDataFrame"] {
    background: #FFFFFF !important;
    border: 1px solid #D5DED3 !important;
    border-radius: 10px !important;
    overflow: hidden !important;
}

/* EXPANDER */

[data-testid="stExpander"] {
    background: #FFFFFF !important;
    border: 1px solid #D5DED3 !important;
    border-radius: 10px !important;
}

[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p {
    color: #173F35 !important;
    font-weight: 700 !important;
}

/* CHECKBOX */

[data-testid="stCheckbox"] label,
[data-testid="stCheckbox"] p {
    color: #25372D !important;
}

/* DOWNLOAD BUTTON */

.stDownloadButton > button {
    background: #173F35 !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    min-height: 46px;
    font-weight: 700 !important;
}

.stDownloadButton > button:hover {
    background: #2F7656 !important;
}

/* RESULT SECTION HEADINGS */

.result-heading {
    color: white;
    font-family: 'Playfair Display', serif;
    font-size: 31px;
    font-weight: 700;
    text-shadow: 0 2px 8px rgba(0,0,0,.6);
    margin-top: 38px;
    margin-bottom: 5px;
}

.result-subtitle {
    color: white;
    font-size: 13px;
    text-shadow: 0 2px 8px rgba(0,0,0,.6);
    margin-bottom: 18px;
}

/* STATUS MESSAGES */

[data-testid="stAlert"] {
    border-radius: 10px !important;
}

/* FOOTER */

.footer {
    text-align: center;
    color: white;
    padding: 30px 0;
    font-size: 12px;
    line-height: 1.8;
    text-shadow: 0 2px 8px rgba(0,0,0,.5);
}

/* RESPONSIVE */

@media(max-width: 700px) {

    .hero {
        min-height: 250px;
        padding: 20px;
    }

    .hero-content h1 {
        font-size: 28px;
    }

    .brand {
        font-size: 17px;
    }

    .nav-right {
        font-size: 8px;
        letter-spacing: .5px;
    }

    [data-testid="stForm"] {
        padding: 15px !important;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        padding: 13px !important;
    }

    .section-title,
    .result-heading {
        font-size: 25px;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. NAVIGATION AND HERO
# =====================================================

st.markdown("""
<div class="navbar">
    <div class="brand">MUSAFIRLY</div>
    <div class="nav-right">EXPLORE · PLAN · DISCOVER</div>
</div>

<div class="hero">
    <div class="hero-content">
        <h1>Discover Your Next Journey</h1>

        <p>
            Your personal AI travel companion.
            Explore beautiful destinations and create
            unforgettable travel experiences with intelligent
            and personalized planning.
        </p>
    </div>
</div>
""", unsafe_allow_html=True)


# =====================================================
# 4. TRAVEL FORM
# =====================================================

st.markdown("""
<div class="section-title">Plan Your Journey</div>

<div class="section-description">
Create a personalized travel experience based on your
destination, budget, interests and available time.
</div>
""", unsafe_allow_html=True)


with st.form("journey_form"):

    st.markdown(
        '<div class="subheading">01. Destination details</div>',
        unsafe_allow_html=True
    )

    c1, c2 = st.columns(2)

    with c1:

        origin = st.text_input(
            "Starting location",
            placeholder="Faisalabad, Pakistan"
        )

        destination = st.text_input(
            "Destination",
            placeholder="Hunza, Pakistan"
        )

    with c2:

        start_date = st.date_input(
            "Travel start date",
            value=date.today(),
            min_value=date.today()
        )

        duration = st.slider(
            "Trip duration",
            1, 30, 5,
            format="%d days"
        )

    st.divider()

    st.markdown(
        '<div class="subheading">02. Budget and travelers</div>',
        unsafe_allow_html=True
    )

    c3, c4, c5 = st.columns(3)

    with c3:

        budget = st.number_input(
            "Total budget",
            min_value=1,
            value=50000,
            step=5000
        )

    with c4:

        currency = st.selectbox(
            "Currency",
            ["PKR", "USD", "EUR", "GBP", "AED"]
        )

    with c5:

        travelers = st.number_input(
            "Number of travelers",
            1, 20, 2
        )

    st.divider()

    st.markdown(
        '<div class="subheading">03. Travel preferences</div>',
        unsafe_allow_html=True
    )

    c6, c7 = st.columns(2)

    with c6:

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

    with c7:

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
        placeholder="Any special requirements or experiences?",
        height=100
    )

    submit = st.form_submit_button(
        "Generate My Travel Itinerary",
        use_container_width=True
    )


# =====================================================
# 5. AI JOURNEY GENERATION
# =====================================================

def generate_journey(details):

    client = Groq(api_key=api_key)

    end_date = details["start_date"] + timedelta(
        days=details["duration"] - 1
    )

    prompt = f"""
You are an expert professional travel planner.

Create a complete personalized travel plan using these details:

Origin: {details["origin"]}
Destination: {details["destination"]}
Start date: {details["start_date"]}
End date: {end_date}
Duration: {details["duration"]} days
Total budget: {details["budget"]} {details["currency"]}
Travelers: {details["travelers"]}
Travel style: {details["travel_style"]}
Interests: {details["interests"]}
Additional preferences: {details["additional_notes"]}

Return ONLY valid JSON.

Use this exact JSON structure:

{{
  "overview": {{
    "title": "Journey title",
    "description": "Personalized journey overview",
    "best_time": "Suggested visiting season",
    "trip_highlights": ["Highlight 1", "Highlight 2"],
    "travel_distance": "Estimated distance or unknown",
    "transport_summary": "Transport recommendation"
  }},

  "daily_itinerary": [
    {{
      "day": 1,
      "date": "Travel date",
      "title": "Day title",
      "activities": [
        {{
          "time": "09:00 AM",
          "place": "Place name",
          "activity": "Activity description",
          "duration": "2 hours",
          "estimated_cost": 1000
        }}
      ],
      "food_recommendations": ["Food suggestion"],
      "daily_tip": "Useful daily tip",
      "daily_estimated_cost": 5000
    }}
  ],

  "budget": {{
    "transportation": 10000,
    "accommodation": 12000,
    "food": 8000,
    "activities": 5000,
    "miscellaneous": 2000,
    "estimated_total": 37000,
    "remaining_budget": 13000,
    "budget_status": "Within budget",
    "budget_explanation": "Explain the calculation"
  }},

  "recommendations": {{
    "transportation": ["Recommendation"],
    "accommodation": ["Recommendation"],
    "local_tips": ["Tip"],
    "safety": ["Safety advice"]
  }},

  "packing_checklist": [
    "Travel document",
    "Suitable clothing"
  ],

  "money_saving_tips": [
    "Money saving suggestion"
  ]
}}

IMPORTANT RULES:

1. Create exactly {details["duration"]} daily itinerary entries.
2. Make the itinerary relevant to {details["destination"]}.
3. Use the user's budget and travel style.
4. Include realistic activity durations and logical schedules.
5. All costs must be numeric in {details["currency"]}.
6. Budget categories must add up to estimated_total.
7. remaining_budget must equal budget minus estimated_total.
8. If budget is insufficient, clearly explain it.
9. Never invent live hotel prices, booking availability or weather.
10. Clearly treat costs as estimates.
11. Avoid repeating the same activities.
12. Use practical and specific travel recommendations.
13. Do not use emojis.
14. Use concise, professional language.
15. Do not use markdown or text outside JSON.
16. If exact travel information is unknown, explicitly say it is an estimate.
17. Do not invent exact distances when unknown.
18. Make daily schedules practical and geographically logical.
19. Consider the number of travelers when estimating expenses.
20. Do not claim that a reservation or booking has been made.
"""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a professional AI travel planner. "
                    "Return accurate, structured JSON only. "
                    "Never fabricate live prices or availability."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        response_format={"type": "json_object"},
        max_tokens=6000,
        temperature=0.4
    )

    content = response.choices[0].message.content

    content = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        content.strip(),
        flags=re.IGNORECASE
    )

    return json.loads(content)


# =====================================================
# 6. DISPLAY HELPERS
# =====================================================

def money(value, currency):

    try:
        return f"{float(value):,.0f} {currency}"

    except (ValueError, TypeError):
        return "Not available"


def display_list(items):

    if not isinstance(items, list) or not items:
        st.write("No information available.")
        return

    for index, item in enumerate(items, 1):
        st.markdown(f"{index}. {item}")


def section_heading(title, description=None):

    st.markdown(
        f'<div class="result-heading">{title}</div>',
        unsafe_allow_html=True
    )

    if description:

        st.markdown(
            f'<div class="result-subtitle">{description}</div>',
            unsafe_allow_html=True
        )


# =====================================================
# 7. RESULT DISPLAY
# =====================================================

def show_results(data, details):

    currency = details["currency"]

    # ---------------------------------------------
    # JOURNEY OVERVIEW
    # ---------------------------------------------

    section_heading(
        "Your Journey Overview",
        "A complete snapshot of your personalized travel experience."
    )

    overview = data.get("overview", {})

    with st.container(border=True):

        st.markdown(
            f"## {overview.get('title', 'Your Journey')}"
        )

        st.write(
            overview.get("description", "")
        )

        st.divider()

        a, b, c = st.columns(3)

        a.metric(
            "Travelers",
            details["travelers"]
        )

        b.metric(
            "Duration",
            f"{details['duration']} days"
        )

        c.metric(
            "Travel style",
            details["travel_style"]
        )

        st.divider()

        a, b = st.columns(2)

        with a:

            st.markdown("**Best time to visit**")

            st.write(
                overview.get("best_time", "Not specified")
            )

        with b:

            st.markdown("**Travel distance**")

            st.write(
                overview.get("travel_distance", "Not specified")
            )

        st.markdown("**Transport overview**")

        st.write(
            overview.get("transport_summary", "")
        )

        st.markdown("**Journey highlights**")

        display_list(
            overview.get("trip_highlights", [])
        )

    # ---------------------------------------------
    # DAILY ITINERARY
    # ---------------------------------------------

    section_heading(
        "Day by Day Itinerary",
        "Your daily activities, timings, destinations and estimated expenses."
    )

    daily = data.get("daily_itinerary", [])

    if not daily:

        st.warning(
            "The AI did not return a daily itinerary."
        )

    else:

        for day in daily:

            with st.container(border=True):

                st.markdown(
                    f"### Day {day.get('day', '')}: "
                    f"{day.get('title', '')}"
                )

                st.caption(
                    day.get("date", "")
                )

                activities = day.get("activities", [])

                if activities:

                    df = pd.DataFrame([

                        {
                            "Time": item.get("time", ""),

                            "Destination": item.get("place", ""),

                            "Activity": item.get("activity", ""),

                            "Duration": item.get("duration", ""),

                            "Estimated Cost": money(
                                item.get("estimated_cost", 0),
                                currency
                            )
                        }

                        for item in activities

                    ])

                    st.dataframe(
                        df,
                        use_container_width=True,
                        hide_index=True
                    )

                else:

                    st.info(
                        "No activities available for this day."
                    )

                col1, col2 = st.columns(2)

                with col1:

                    st.markdown("**Food recommendations**")

                    display_list(
                        day.get("food_recommendations", [])
                    )

                with col2:

                    st.markdown("**Daily travel tip**")

                    st.write(
                        day.get("daily_tip", "")
                    )

                    st.metric(
                        "Estimated daily expense",
                        money(
                            day.get("daily_estimated_cost", 0),
                            currency
                        )
                    )

    # ---------------------------------------------
    # BUDGET DASHBOARD
    # ---------------------------------------------

    section_heading(
        "Budget Dashboard",
        "Understand where your travel budget will be spent."
    )

    budget_data = data.get("budget", {})

    budget_items = [
        ("Transportation", "transportation"),
        ("Accommodation", "accommodation"),
        ("Food", "food"),
        ("Activities", "activities"),
        ("Miscellaneous", "miscellaneous")
    ]

    with st.container(border=True):

        st.markdown("### Estimated expense breakdown")

        budget_rows = [

            {
                "Expense category": label,

                "Estimated cost": money(
                    budget_data.get(key, 0),
                    currency
                )
            }

            for label, key in budget_items

        ]

        st.dataframe(
            pd.DataFrame(budget_rows),
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Your budget",
            money(
                details["budget"],
                currency
            )
        )

        c2.metric(
            "Estimated expenses",
            money(
                budget_data.get("estimated_total", 0),
                currency
            )
        )

        c3.metric(
            "Remaining budget",
            money(
                budget_data.get("remaining_budget", 0),
                currency
            )
        )

        st.markdown("**Budget status**")

        status = budget_data.get(
            "budget_status",
            "Not specified"
        )

        if "within" in status.lower():

            st.success(status)

        elif (
            "exceed" in status.lower()
            or "insufficient" in status.lower()
        ):

            st.warning(status)

        else:

            st.info(status)

        st.write(
            budget_data.get("budget_explanation", "")
        )

    # ---------------------------------------------
    # TRAVEL RECOMMENDATIONS
    # ---------------------------------------------

    section_heading(
        "Travel Recommendations",
        "Useful information to make your journey smoother."
    )

    recommendations = data.get(
        "recommendations",
        {}
    )

    with st.container(border=True):

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("### Transportation")

            display_list(
                recommendations.get("transportation", [])
            )

            st.markdown("### Accommodation")

            display_list(
                recommendations.get("accommodation", [])
            )

        with col2:

            st.markdown("### Local travel tips")

            display_list(
                recommendations.get("local_tips", [])
            )

            st.markdown("### Safety advice")

            display_list(
                recommendations.get("safety", [])
            )

    # ---------------------------------------------
    # PACKING CHECKLIST
    # ---------------------------------------------

    section_heading(
        "Packing Checklist",
        "Everything you should consider taking on your trip."
    )

    with st.container(border=True):

        checklist = data.get(
            "packing_checklist",
            []
        )

        if checklist:

            for index, item in enumerate(checklist):

                st.checkbox(
                    str(item),
                    key=f"packing_{index}"
                )

        else:

            st.write(
                "No packing recommendations available."
            )

    # ---------------------------------------------
    # MONEY SAVING TIPS
    # ---------------------------------------------

    section_heading(
        "Smart Money Saving Tips",
        "Make the most of your available travel budget."
    )

    with st.container(border=True):

        display_list(
            data.get("money_saving_tips", [])
        )

    # ---------------------------------------------
    # DOWNLOAD TRAVEL PLAN
    # ---------------------------------------------

    section_heading(
        "Download Your Travel Plan",
        "Save your personalized itinerary for future reference."
    )

    download_data = {

        "journey_overview": overview,

        "daily_itinerary": daily,

        "budget": budget_data,

        "recommendations": recommendations,

        "packing_checklist": data.get(
            "packing_checklist", []
        ),

        "money_saving_tips": data.get(
            "money_saving_tips", []
        )
    }

    with st.container(border=True):

        st.markdown("### Your travel documents")

        st.download_button(
            "Download Complete Travel Plan (JSON)",

            data=json.dumps(
                download_data,
                indent=4,
                ensure_ascii=False
            ),

            file_name="musafirly_travel_plan.json",

            mime="application/json",

            use_container_width=True
        )

        markdown_text = f"""
# {overview.get('title', 'My Travel Plan')}

## Journey Overview

{overview.get('description', '')}

## Daily Itinerary

"""

        for day in daily:

            markdown_text += (
                f"\n### Day {day.get('day')}: "
                f"{day.get('title')}\n"
            )

            markdown_text += (
                f"\nDate: {day.get('date', '')}\n"
            )

            for activity in day.get("activities", []):

                markdown_text += (

                    f"\n**{activity.get('time')} | "
                    f"{activity.get('place')}**\n\n"

                    f"{activity.get('activity')}\n\n"

                    f"Duration: {activity.get('duration')}\n\n"

                    f"Estimated Cost: "
                    f"{money(activity.get('estimated_cost'), currency)}\n"
                )

        markdown_text += "\n## Budget Breakdown\n"

        for label, key in budget_items:

            markdown_text += (
                f"\n{label}: "
                f"{money(budget_data.get(key, 0), currency)}"
            )

        markdown_text += (
            f"\n\nEstimated Total: "
            f"{money(budget_data.get('estimated_total', 0), currency)}"
        )

        markdown_text += (
            f"\n\nRemaining Budget: "
            f"{money(budget_data.get('remaining_budget', 0), currency)}"
        )

        st.download_button(
            "Download Readable Itinerary (Markdown)",

            data=markdown_text,

            file_name="musafirly_itinerary.md",

            mime="text/markdown",

            use_container_width=True
        )


# =====================================================
# 8. GENERATE ITINERARY
# =====================================================

if "journey_result" not in st.session_state:
    st.session_state.journey_result = None

if "journey_details" not in st.session_state:
    st.session_state.journey_details = None


if submit:

    if not api_key:

        st.error(
            "GROQ_API_KEY is missing. Configure your API key first."
        )

    elif not origin.strip() or not destination.strip():

        st.warning(
            "Please enter your starting location and destination."
        )

    elif not interests:

        st.warning(
            "Please select at least one interest."
        )

    elif budget <= 0:

        st.warning(
            "Please enter a valid budget."
        )

    else:

        details = {

            "origin": origin.strip(),

            "destination": destination.strip(),

            "start_date": start_date,

            "duration": duration,

            "travelers": travelers,

            "travel_style": travel_style,

            "budget": budget,

            "currency": currency,

            "interests": interests,

            "additional_notes": additional_notes
        }

        with st.spinner(
            "Your personalized journey is being prepared..."
        ):

            try:

                result = generate_journey(details)

                st.session_state.journey_result = result

                st.session_state.journey_details = details

                st.success(
                    "Your personalized itinerary is ready!"
                )

            except json.JSONDecodeError:

                st.error(
                    "The AI returned an invalid structured response. "
                    "Please try generating your itinerary again."
                )

            except Exception as error:

                st.error(
                    f"Unable to generate itinerary: {error}"
                )


# =====================================================
# 9. SHOW SAVED RESULTS
# =====================================================

if (
    st.session_state.journey_result
    and st.session_state.journey_details
):

    st.divider()

    show_results(
        st.session_state.journey_result,
        st.session_state.journey_details
    )


# =====================================================
# 10. FOOTER
# =====================================================

st.divider()

st.markdown("""
<div class="footer">

    <div style="
        font-size:24px;
        font-weight:800;
        letter-spacing:3px;
    ">
        MUSAFIRLY
    </div>

    <br>

    Your AI-powered companion for smarter journeys.

    <br><br>

    EXPLORE · PLAN · DISCOVER

</div>
""", unsafe_allow_html=True)
