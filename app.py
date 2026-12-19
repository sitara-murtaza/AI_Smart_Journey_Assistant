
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
    .stApp {
        background-color: #F5F8F7;
    }

    .main-title {
        font-size: 40px;
        font-weight: 800;
        color: #123C35;
        text-align: center;
    }

    .subtitle {
        text-align: center;
        color: #64748B;
        font-size: 17px;
        margin-bottom: 30px;
    }

    .stButton > button {
        background-color: #147D64;
        color: white;
        border-radius: 10px;
        border: none;
        height: 48px;
        font-weight: bold;
        width: 100%;
    }

    .stButton > button:hover {
        background-color: #0D5E4C;
        color: white;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------
# 3. Application Header
# --------------------------------

st.markdown(
    '<div class="main-title">🌍 AI Smart Journey Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Plan smarter, travel better, and explore the world with AI.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# --------------------------------
# 4. Groq API Configuration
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
# 5. User Input Form
# --------------------------------

st.subheader("✈️ Plan Your Journey")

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
        "✨ Generate My Smart Journey"
    )


# --------------------------------
# 6. AI Journey Generation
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
# 7. Display AI Response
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

                st.success(
                    "Your personalized journey is ready!"
                )

                st.divider()

                st.subheader("🧳 Your Smart Travel Plan")

                st.markdown(result)

                st.download_button(
                    label="📥 Download Your Travel Plan",
                    data=result,
                    file_name="my_smart_journey.md",
                    mime="text/markdown"
                )

            except Exception as e:

                st.error(
                    f"Something went wrong: {str(e)}"
                )

st.divider()

st.markdown(
    "<center>🌍 AI Smart Journey Assistant | "
    "Powered by Groq AI</center>",
    unsafe_allow_html=True
)
