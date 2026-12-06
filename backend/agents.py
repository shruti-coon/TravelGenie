from pydantic import BaseModel, Field
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

from backend.tools import search_web

load_dotenv()

# ==========================================
# STRUCTURED REVIEW OUTPUT
# ==========================================

class ReviewDecision(BaseModel):

    approved: bool = Field(
        description="Whether the itinerary meets the review criteria."
    )

    feedback: str = Field(
        description="Problems found and improvements required."
    )
# ==========================================
# LLM CONFIGURATION
# ==========================================

def get_llm(max_tokens=400):
    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing in .env")

    if not model:
        raise ValueError("GROQ_MODEL is missing in .env")

    return ChatGroq(
        model=model,
        max_tokens=max_tokens,
        temperature=0.2,
        api_key=api_key
    )


# ==========================================
# COMMON AGENT FUNCTION
# ==========================================

def call_agent(system_prompt: str, user_input: str):

    llm = get_llm()

    response = llm.invoke([
        ("system", system_prompt),
        ("human", user_input)
    ])

    return response.content


# ==========================================
# AGENT 1: DESTINATION RESEARCHER
# ==========================================

def destination_agent(state):

    destination = state["destination"]

    search_results = search_web(
        f"Best tourist attractions, culture, experiences "
        f"and travel tips in {destination}"
    )

    prompt = """
    You are an expert destination research agent.

    Research the destination and provide:

    1. Important tourist attractions
    2. Cultural experiences
    3. Popular activities
    4. Local food recommendations
    5. Transportation information
    6. Important travel tips
    7. Best areas to explore

    Use the supplied research results.
    Do not invent facts.
    Mention uncertainty where information is insufficient.
    """

    result = call_agent(
        prompt,
        f"""
        Destination: {destination}

        Travel dates: {state.get("travel_dates", "Not specified")}

        Traveller preferences: {state.get("preferences", [])}

        Research results:
        {search_results}
        """
    )

    return {
        "destination_research": result
    }


# ==========================================
# AGENT 2: FLIGHT RESEARCHER
# ==========================================

def flight_agent(state):

    query = (
        f"Flights from {state['origin']} to "
        f"{state['destination']} travel information "
        f"airlines routes and typical fares"
    )

    search_results = search_web(query)

    prompt = """
    You are a flight research agent.

    Analyze the provided flight research.

    Include:
    1. Airlines operating relevant routes, if verified
    2. Possible connecting airports
    3. Typical fare information, if available
    4. Approximate travel duration, if available
    5. Booking considerations

    IMPORTANT:
    Do not claim that fares or seats are live or confirmed.
    Clearly distinguish verified information from estimates.
    """

    result = call_agent(
        prompt,
        f"""
        Origin: {state['origin']}
        Destination: {state['destination']}
        Dates: {state.get('travel_dates', 'Not specified')}

        Search results:
        {search_results}
        """
    )

    return {
        "flight_research": result
    }


# ==========================================
# AGENT 3: HOTEL RESEARCHER
# ==========================================

def hotel_agent(state):

    destination = state["destination"]

    search_results = search_web(
        f"Best hotels and accommodation in {destination} "
        f"for different budgets"
    )

    prompt = """
    You are a hotel research agent.

    Analyze the search results and recommend:

    1. Suitable areas to stay
    2. Budget accommodation
    3. Mid-range accommodation
    4. Luxury accommodation
    5. Approximate price ranges, if available
    6. Important booking considerations

    Do not invent hotel prices or availability.
    Do not claim that any accommodation is booked.
    """

    result = call_agent(
        prompt,
        f"""
        Destination: {destination}
        Travellers: {state.get('travellers', 1)}
        Budget: {state.get('budget', 'Not specified')}
        Currency: {state.get('currency', 'INR')}

        Search results:
        {search_results}
        """
    )

    return {
        "hotel_research": result
    }


# ==========================================
# AGENT 4: BUDGET ANALYST
# ==========================================
def budget_agent(state):

    prompt = """
    You are a travel budget analyst.

    Analyze the travel expenses.

    Consider:
    1. Flights
    2. Hotels
    3. Food
    4. Transportation
    5. Activities

    Compare expenses with the user's budget.

    Identify possible savings and budget risks.

    Keep your answer concise.
    Clearly distinguish estimates from confirmed prices.
    """

    flight_info = str(
        state.get("flight_research", "")
    )[:1000]

    hotel_info = str(
        state.get("hotel_research", "")
    )[:1000]

    result = call_agent(
        prompt,
        f"""
        Budget: {state.get('budget')}
        Currency: {state.get('currency')}
        Travellers: {state.get('travellers')}

        Flight information:
        {flight_info}

        Hotel information:
        {hotel_info}
        """
    )

    return {
        "budget_analysis": result
    }

# ==========================================
# AGENT 5: ITINERARY PLANNER
# ==========================================

def itinerary_agent(state):

    prompt = """
    You are an expert travel itinerary planner.

    Create a practical day-wise travel itinerary.

    For every day include:

    1. Morning activities
    2. Afternoon activities
    3. Evening activities
    4. Food recommendations
    5. Transportation suggestions

    Consider the user's preferences and budget.

    Avoid unrealistic schedules.
    Do not invent opening hours or prices.

    If reviewer feedback is provided, you MUST address
    the identified problems while improving the itinerary.

    Keep the response concise and useful.
    """

    destination_info = str(
        state.get("destination_research", "")
    )[:2500]

    budget_info = str(
        state.get("budget_analysis", "")
    )[:1500]

    review_feedback = state.get("review_feedback", "")

    user_input = f"""
    Destination: {state['destination']}

    Origin: {state.get('origin')}

    Travel dates: {state.get('travel_dates')}

    Travellers: {state.get('travellers')}

    Budget: {state.get('budget')} {state.get('currency')}

    Preferences: {state.get('preferences')}

    Destination Research:
    {destination_info}

    Budget Analysis:
    {budget_info}

    Reviewer Feedback:
    {review_feedback if review_feedback else "No previous feedback. Create the initial itinerary."}

    Revision Number:
    {state.get('revision_count', 0)}
    """

    result = call_agent(prompt, user_input)

    return {
        "itinerary": result
    }

# ==========================================
# AGENT 6: TRAVEL REVIEWER
# ==========================================

def review_agent(state):

    prompt = """
    You are a strict travel plan reviewer.

    Evaluate the proposed itinerary.

    Check:

    1. Budget feasibility
    2. Travel time feasibility
    3. Daily schedule feasibility
    4. Whether user preferences are considered
    5. Whether important information is missing
    6. Potential travel risks

    APPROVE the itinerary if it is reasonably practical
    and major issues have been addressed.

    REJECT the itinerary if significant problems remain.

    Do not reject a plan merely because live booking
    information is unavailable. Instead, require clear
    disclosure of estimates and uncertainty.

    Provide actionable feedback.

    Return the structured output requested by the schema.
        IMPORTANT OUTPUT FORMAT:

    Return your response as valid JSON.

    The JSON must contain exactly these fields:

    {
        "approved": true,
        "feedback": "Your review feedback here"
    }

    The approved field must be a boolean.
    The feedback field must be a string.

    Do not include markdown code fences.
    """

    llm = get_llm(max_tokens=1500)

    structured_llm = llm.with_structured_output(
        ReviewDecision,
        method="json_mode"
    )

    decision = structured_llm.invoke([
        ("system", prompt),
        (
            "human",
            f"""
            User request:
            {state.get('user_request')}

            Budget analysis:
            {str(state.get('budget_analysis', ''))[:1000]}

            Itinerary:
            {str(state.get('itinerary', ''))[:2500]}

            Flight research:
            {str(state.get('flight_research', ''))[:700]}

            Hotel research:
            {str(state.get('hotel_research', ''))[:700]}
            """
        )
    ])

    status = "approved" if decision.approved else "revise"

    print("\n========== TRAVEL REVIEW ==========")
    print("Status:", status.upper())
    print("Feedback:", decision.feedback)
    print("===================================\n")

    return {
        "review": decision.feedback,
        "review_status": status,
        "review_feedback": decision.feedback
    }
# ==========================================
# AGENT 6.1: ITINERARY REVISION AGENT
# ==========================================

def itinerary_revision_agent(state):

    print("\nTravelGenie is improving the itinerary...")

    result = itinerary_agent(state)

    current_revision = state.get("revision_count", 0)

    return {
        "itinerary": result["itinerary"],
        "revision_count": current_revision + 1
    }

# ==========================================
# AGENT 7: FINAL PLAN GENERATOR
# ==========================================

def final_plan_agent(state):

    print("\nTravelGenie is generating the final plan...")

    prompt = """
    You are TravelGenie's final travel plan generator.

    Create a complete, practical travel plan using all supplied information.

    Follow this structure:

    1. Trip Overview
    2. Destination Highlights
    3. Flight Information
    4. Accommodation Recommendations
    5. Detailed Budget Breakdown
    6. Complete Day-wise Itinerary
    7. Travel Tips and Safety
    8. Review and Recommendations

    Requirements:
    - Include all five requested travel days.
    - Include estimated costs in the requested currency.
    - Clearly distinguish verified information from estimates.
    - Mention missing information and uncertainties.
    - Never invent hotel bookings, flight availability, or prices.
    - Do not invent personal preferences or accessibility requirements.
    - Clearly flag if the estimated expenses exceed the user's budget.
    - Never claim that bookings have been made.

    Produce a detailed but readable response.
    """

    user_input = f"""
    User request:
    {state.get('user_request')}

    Destination research:
    {str(state.get('destination_research', ''))[:1500]}

    Flight research:
    {str(state.get('flight_research', ''))[:1000]}

    Hotel research:
    {str(state.get('hotel_research', ''))[:1000]}

    Budget analysis:
    {str(state.get('budget_analysis', ''))[:1500]}

    Itinerary:
    {str(state.get('itinerary', ''))[:3000]}

    Review:
    {state.get('review')}
    """

    # Give the final agent a larger output allowance.
    llm = get_llm(max_tokens=2500)

    response = llm.invoke([
        ("system", prompt),
        ("human", user_input)
    ])

    result = response.content

    print("Final plan generated.")
    print("Final plan length:", len(result) if result else 0)

    return {
        "final_plan": result or "Unable to generate the final travel plan."
    }