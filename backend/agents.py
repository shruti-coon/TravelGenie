import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

from backend.tools import search_web

load_dotenv()


# ==========================================
# LLM CONFIGURATION
# ==========================================

def get_llm():

    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv("GROQ_MODEL")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing in .env")

    if not model:
        raise ValueError("GROQ_MODEL is missing in .env")

    return ChatGroq(
        model=model,
        max_tokens=400,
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
    Keep the response concise and useful.
    """

    # Limit research context to control token usage
    destination_info = str(
        state.get("destination_research", "")
    )[:2500]

    budget_info = str(
        state.get("budget_analysis", "")
    )[:1500]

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
    4. Whether preferences are considered
    5. Whether important information is missing
    6. Potential travel risks

    Provide:
    - Overall assessment
    - Problems identified
    - Suggested improvements
    - Final recommendations

    Do not approve unsupported claims as verified.
    """

    result = call_agent(
        prompt,
        f"""
        User request: {state.get('user_request')}

        Budget analysis:
        {state.get('budget_analysis')}

        Itinerary:
        {state.get('itinerary')}

        Flight research:
        {state.get('flight_research')}

        Hotel research:
        {state.get('hotel_research')}
        """
    )

    return {
        "review": result
    }


# ==========================================
# AGENT 7: FINAL PLAN GENERATOR
# ==========================================

def final_plan_agent(state):

    prompt = """
    You are TravelGenie's final travel plan generator.

    Combine all the research into one organized travel plan.

    Structure your response as:

    1. Trip Overview
    2. Destination Highlights
    3. Flight Information
    4. Accommodation Recommendations
    5. Budget Breakdown
    6. Day-wise Itinerary
    7. Travel Tips
    8. Review and Recommendations

    Make the output readable and practical.

    Clearly label estimated and unverified information.
    Never claim that bookings have been made.
    """

    result = call_agent(
        prompt,
        f"""
        User request:
        {state.get('user_request')}

        Destination research:
        {state.get('destination_research')}

        Flight research:
        {state.get('flight_research')}

        Hotel research:
        {state.get('hotel_research')}

        Budget analysis:
        {state.get('budget_analysis')}

        Itinerary:
        {state.get('itinerary')}

        Review:
        {state.get('review')}
        """
    )

    return {
        "final_plan": result
    }