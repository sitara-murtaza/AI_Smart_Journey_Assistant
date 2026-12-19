
import os
import re
import io
import streamlit as st
from groq import Groq
from dotenv import load_dotenv
from datetime import date

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable
)
from reportlab.lib.units import inch
from xml.sax.saxutils import escape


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

.tagline {
    font-size: 13px;
    color: #52627D;
    margin-top: 5px;
    font-weight: 500;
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

/* Headings */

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

/* Form */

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

@media (max-width: 768px) {
    .hero {
        padding: 35px 20px;
        min-height: 240px;
    }

    .hero h1 {
        font-size: 34px;
    }
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. PDF GENERATION FUNCTION
# ==========================================

def generate_pdf(content):

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=23,
        leading=30,
        textColor=colors.HexColor("#103778"),
        alignment=TA_CENTER,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=15,
        leading=20,
        textColor=colors.HexColor("#103778"),
        spaceBefore=14,
        spaceAfter=8
    )

    body_style = ParagraphStyle(
        "CustomBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=10,
        leading=16,
        textColor=colors.HexColor("#263653"),
        spaceAfter=7
    )

    story = []

    story.append(
        Paragraph("MUSAFIRLY", title_style)
    )

    story.append(
        Paragraph(
            "Your Personalized Smart Travel Plan",
            ParagraphStyle(
                "Subtitle",
                parent=body_style,
                alignment=TA_CENTER,
                textColor=colors.HexColor("#64748B"),
                fontSize=11
            )
        )
    )

    story.append(Spacer(1, 15))

    story.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=colors.HexColor("#DCE4F1")
        )
    )

    story.append(Spacer(1, 15))

    for line in content.split("\n"):

        line = line.strip()

        if not line:
            story.append(Spacer(1, 5))
            continue

        if line.startswith("# "):

            text = escape(line[2:])

            story.append(
                Paragraph(text, heading_style)
            )

        elif line.startswith("## "):

            text = escape(line[3:])

            story.append(
                Paragraph(text, heading_style)
            )

        elif line.startswith("### "):

            text = escape(line[4:])

            story.append(
                Paragraph(
                    text,
                    ParagraphStyle(
                        "SmallHeading",
                        parent=heading_style,
                        fontSize=12
                    )
                )
            )

        elif line.startswith(("- ", "* ")):

            text = escape(line[2:])

            story.append(
                Paragraph(
                    "&#8226; " + text,
                    body_style
                )
            )

        elif re.match(r"^\d+\.\s", line):

            text = escape(line)

            story.append(
                Paragraph(text, body_style)
            )

        else:

            text = escape(line)

            text = re.sub(
                r"\*\*(.*?)\*\*",
                r"<b>\1</b>",
                text
            )

            text = re.sub(
                r"\*(.*?)\*",
                r"<i>\1</i>",
                text
            )

            story.append(
                Paragraph(text, body_style)
            )

    doc.build(story)

    pdf = buffer.getvalue()

    buffer.close()

    return pdf


# ==========================================
# 4. NAVIGATION HEADER
# ==========================================

nav_col1, nav_col2 = st.columns([4, 1])

with nav_col1:

    st.html("""
    <div class="nav-container">

        <div>
            <div class="logo">MUSAFIRLY</div>

            <div class="logo-subtitle">
                AI Smart Journey Assistant
            </div>

            <div class="tagline">
                Discover More. Travel Better.
            </div>
        </div>

    </div>
    """)

with nav_col2:

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    if st.button(
        "Plan Your Trip",
        key="nav_plan_button",
        use_container_width=True
    ):

        st.session_state.pop("journey_result", None)

        st.rerun()


# ==========================================
# 5. AI JOURNEY GENERATION FUNCTION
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
# 6. DISPLAY GENERATED RESULT
# ==========================================

if "journey_result" in st.session_state:

    st.title("Your Personalized Smart Journey")

    st.markdown("---")

    st.markdown(
        st.session_state["journey_result"]
    )

    st.markdown("---")

    # Generate PDF

    pdf_file = generate_pdf(
        st.session_state["journey_result"]
    )

    st.download_button(
        label="Download Travel Plan as PDF",
        data=pdf_file,
        file_name="Musafirly_Travel_Plan.pdf",
        mime="application/pdf",
        use_container_width=True
    )

    if st.button(
        "Plan Another Journey",
        use_container_width=True
    ):

        st.session_state.pop("journey_result", None)

        st.rerun()

    st.stop()


# ==========================================
# 7. HERO SECTION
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
# 8. JOURNEY PLANNING FORM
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
# 9. PROCESS FORM SUBMISSION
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
            "Preparing your personalized journey..."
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

                st.session_state["journey_result"] = result

                st.rerun()

            except Exception as e:

                st.error(
                    f"Something went wrong: {str(e)}"
                )


# ==========================================
# 10. POPULAR DESTINATIONS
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
# 11. AI TRAVEL PLAN PREVIEW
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
# 12. FEATURES SECTION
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
# 13. FOOTER
# ==========================================

st.html("""
<div class="footer">

    <h3 style="color:#103D87;">MUSAFIRLY</h3>

    AI Smart Journey Assistant

    <p>
        Discover More. Travel Better.
    </p>

    © 2026 Musafirly. All Rights Reserved.

</div>
""")
