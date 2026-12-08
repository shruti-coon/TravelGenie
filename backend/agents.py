from pydantic import BaseModel, Field
from typing import Optional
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
class BudgetEstimate(BaseModel):
    flights: Optional[float] = Field(
        description="Estimated total flight cost for all travellers, or null if unavailable."
    )

    hotels: Optional[float] = Field(
        description="Estimated total accommodation cost for the complete trip, or null if unavailable."
    )

    food: Optional[float] = Field(
        description="Estimated total food cost for all travellers, or null if unavailable."
    )

    activities: Optional[float] = Field(
        description="Estimated total activities and attraction cost, or null if unavailable."
    )

    local_transport: Optional[float] = Field(
        description="Estimated total local transportation cost, or null if unavailable."
    )

    estimation_notes: str = Field(
        description="Explain the basis of estimates and identify assumptions or missing information."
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

    print("\nTravelGenie is analyzing the trip budget...")

    from backend.tools import calculate_budget

    # ==========================================
    # STEP 1: COLLECT RESEARCH
    # ==========================================

    flight_info = str(
        state.get("flight_research", "")
    )[:1500]

    hotel_info = str(
        state.get("hotel_research", "")
    )[:1500]

    destination_info = str(
        state.get("destination_research", "")
    )[:1500]

    # ==========================================
    # STEP 2: ASK LLM FOR STRUCTURED ESTIMATES
    # ==========================================

    prompt = """
    You are TravelGenie's travel budget estimation agent.

    Analyze the provided travel research and estimate the
    expenses for the complete trip.

    Return valid JSON with these exact fields:

    {
        "flights": 0,
        "hotels": 0,
        "food": 0,
        "activities": 0,
        "local_transport": 0,
        "estimation_notes": "Explanation of estimates"
    }

    IMPORTANT RULES:

    1. All costs must use the requested currency.
    2. Estimate costs for the entire trip and all travellers.
    3. Do not confuse per-person costs with total trip costs.
    4. Use research-supported prices wherever available.
    5. You may provide clearly identified approximate planning
       estimates for categories without exact prices, but
       explain the assumptions in estimation_notes.
    6. If a category cannot be reasonably estimated, return null.
    7. Never claim estimated prices are confirmed prices.
    8. Do not invent flight bookings or hotel reservations.

    The output must be valid JSON.
    """

    llm = get_llm(max_tokens=1200)

    structured_llm = llm.with_structured_output(
        BudgetEstimate,
        method="json_mode"
    )

    estimate = structured_llm.invoke([
        ("system", prompt),
        (
            "human",
            f"""
            Trip destination: {state.get('destination')}
            Origin: {state.get('origin')}
            Travel dates: {state.get('travel_dates')}
            Travellers: {state.get('travellers')}
            Trip budget: {state.get('budget')}
            Currency: {state.get('currency')}

            Flight research:
            {flight_info}

            Hotel research:
            {hotel_info}

            Destination research:
            {destination_info}

            Estimate the complete trip expenses.
            """
        )
    ])

    # ==========================================
    # STEP 3: EXTRACT NUMERICAL ESTIMATES
    # ==========================================

    expenses = {
        "flights": estimate.flights,
        "hotels": estimate.hotels,
        "food": estimate.food,
        "activities": estimate.activities,
        "local_transport": estimate.local_transport
    }

    known_expenses = {
        category: amount
        for category, amount in expenses.items()
        if amount is not None
    }

    missing_categories = [
        category
        for category, amount in expenses.items()
        if amount is None
    ]

    budget = state.get("budget")
    currency = state.get("currency", "INR")

    # ==========================================
    # STEP 4: PYTHON BUDGET CALCULATION
    # ==========================================

    budget_breakdown = None

    known_cost_subtotal = round(
        sum(known_expenses.values()), 2
    )

    if not missing_categories and budget is not None:

        budget_breakdown = calculate_budget(
            total_budget=budget,
            expenses=known_expenses,
            contingency_rate=0.10,
            currency=currency
        )

        print("\nBudget calculation completed.")
        print("Estimated total:", budget_breakdown["total_estimated_cost"])
        print("Remaining budget:", budget_breakdown["remaining_budget"])

    else:

        print("\nBudget estimate is incomplete.")
        print("Missing categories:", missing_categories)

    # ==========================================
    # STEP 5: GENERATE BUDGET ANALYSIS
    # ==========================================

    analysis = f"""
    TRAVEL BUDGET ANALYSIS

    Total Budget: {budget} {currency}

    Expense Estimates:
    {expenses}

    Known Expense Subtotal:
    {known_cost_subtotal} {currency}

    Missing Categories:
    {missing_categories}

    Estimation Notes:
    {estimate.estimation_notes}

    """

    if budget_breakdown:

        analysis += f"""
        PYTHON-CALCULATED RESULTS:

        Base Expenses: {budget_breakdown['total_expenses']} {currency}

        Contingency:
        {budget_breakdown['contingency_amount']} {currency}

        Total Estimated Cost:
        {budget_breakdown['total_estimated_cost']} {currency}

        Remaining Budget:
        {budget_breakdown['remaining_budget']} {currency}

        Over Budget:
        {budget_breakdown['over_budget_amount']} {currency}

        Budget Utilization:
        {budget_breakdown['utilization_percentage']}%

        Within Budget:
        {budget_breakdown['within_budget']}
        """

    else:

        analysis += """
        IMPORTANT:
        A complete budget calculation is unavailable because
        some expense categories are missing.

        The known expense subtotal is not the final trip cost.
        """

    print("Budget analysis completed.")

    # ==========================================
    # STEP 6: UPDATE LANGGRAPH STATE
    # ==========================================

    return {
        "budget_analysis": analysis,
        "budget_estimates": expenses,
        "budget_breakdown": budget_breakdown,
        "budget_estimate_complete": len(missing_categories) == 0,
        "budget_missing_categories": missing_categories,
        "known_cost_subtotal": known_cost_subtotal
    }

# ==========================================
# AGENT 5: INTELLIGENT ITINERARY PLANNER
# ==========================================

def itinerary_agent(state):

    print("\nTravelGenie is creating your itinerary...")

    prompt = """
    You are TravelGenie's expert AI travel itinerary planner.

    Your task is to create a detailed, realistic and personalized
    travel itinerary using the user's requirements and available
    research.

    IMPORTANT REQUIREMENTS:

    1. Follow the exact trip duration requested by the user.
    2. Cover every travel day. Never skip a day.
    3. Consider the user's destination, origin, dates, budget,
       number of travellers and preferences.
    4. Use the supplied destination, flight and hotel research.
    5. Group nearby attractions together to minimize travel time.
    6. Avoid unrealistic schedules and excessive activities.
    7. Consider arrival and departure logistics.
    8. Do not invent confirmed flight schedules, hotel bookings,
       opening hours or live prices.
    9. Clearly label estimated costs and uncertain information.
    10. Do not recommend activities that contradict the user's
        stated preferences.
    11. Keep the overall plan consistent with the available budget.
    12. If the reviewer provides feedback, address every
        reasonable issue in the revised itinerary.

    OUTPUT STRUCTURE:

    # Trip Overview
    - Destination
    - Duration
    - Travellers
    - Travel dates
    - Travel style

    # Day-wise Itinerary

    For EVERY requested day, use this structure:

    ## Day 1 – [Day Theme]

    Morning:
    - Activities and attractions
    - Suggested locations

    Afternoon:
    - Activities and attractions
    - Suggested locations

    Evening:
    - Activities and experiences

    Food Recommendations:
    - Local dishes or food experiences

    Transportation:
    - Suggested transport options

    Estimated Daily Expense:
    - Approximate cost, if supported by available information.
    - Otherwise clearly state that the cost is unavailable.

    Repeat this structure for every travel day.

    # Practical Travel Recommendations
    - Transportation advice
    - Cultural considerations
    - Weather considerations, if supported by research
    - Important uncertainties

    IMPORTANT:
    A complete itinerary is more important than a short response.
    Never replace the daily itinerary with a brief summary.
    Do not fabricate information to fill missing details.
    """

    destination_info = str(
        state.get("destination_research", "")
    )[:2500]

    flight_info = str(
        state.get("flight_research", "")
    )[:1000]

    hotel_info = str(
        state.get("hotel_research", "")
    )[:1000]

    budget_info = str(
        state.get("budget_analysis", "")
    )[:1500]

    review_feedback = state.get("review_feedback", "")

    user_input = f"""
    USER REQUIREMENTS:

    Original Request:
    {state.get('user_request', '')}

    Origin:
    {state.get('origin', 'Not specified')}

    Destination:
    {state.get('destination', 'Not specified')}

    Travel Dates:
    {state.get('travel_dates', 'Not specified')}

    Number of Travellers:
    {state.get('travellers', 'Not specified')}

    Total Budget:
    {state.get('budget', 'Not specified')}
    {state.get('currency', '')}

    Preferences:
    {state.get('preferences', [])}

    DESTINATION RESEARCH:
    {destination_info}

    FLIGHT RESEARCH:
    {flight_info}

    HOTEL RESEARCH:
    {hotel_info}

    BUDGET ANALYSIS:
    {budget_info}

    REVIEWER FEEDBACK:
    {review_feedback if review_feedback else "No previous feedback. Generate the initial itinerary."}

    REVISION NUMBER:
    {state.get('revision_count', 0)}

    Generate the complete itinerary following all instructions.
    """

    # Higher token allowance for detailed itinerary generation.
    llm = get_llm(max_tokens=2500)

    response = llm.invoke([
        ("system", prompt),
        ("human", user_input)
    ])

    result = response.content

    print("Itinerary generated.")
    print("Itinerary length:", len(result) if result else 0)

    return {
        "itinerary": result or "Unable to generate the itinerary."
    }
# ==========================================
# AGENT: ITINERARY REVISION
# ==========================================

def itinerary_revision_agent(state):

    print("\nTravelGenie is improving the itinerary...")

    current_revision = state.get("revision_count", 0)

    # Generate an improved itinerary using reviewer feedback
    result = itinerary_agent(state)

    print(f"Itinerary revision {current_revision + 1} completed.")

    return {
        "itinerary": result.get(
            "itinerary",
            state.get("itinerary", "")
        ),
        "revision_count": current_revision + 1
    }

# ==========================================
# AGENT 6: ITINERARY REVIEWER
# ==========================================

def review_agent(state):

    print("\nTravelGenie is reviewing the itinerary...")

    llm = get_llm(max_tokens=1500)

    structured_llm = llm.with_structured_output(
        ReviewDecision,
        method="json_mode"
    )

    # ==========================================
    # STEP 1: GET STRUCTURED BUDGET INFORMATION
    # ==========================================

    budget = state.get("budget")
    currency = state.get("currency", "INR")

    budget_breakdown = state.get("budget_breakdown")
    budget_estimates = state.get("budget_estimates", {})

    missing_categories = state.get(
        "budget_missing_categories", []
    )

    # ==========================================
    # STEP 2: PREPARE BUDGET CONTEXT
    # ==========================================

    if budget_breakdown:

        budget_context = f"""
        OFFICIAL PYTHON-CALCULATED BUDGET:

        User Budget: {budget} {currency}

        Base Expenses:
        {budget_breakdown['total_expenses']} {currency}

        Contingency:
        {budget_breakdown['contingency_amount']} {currency}

        Total Estimated Cost:
        {budget_breakdown['total_estimated_cost']} {currency}

        Remaining Budget:
        {budget_breakdown['remaining_budget']} {currency}

        Over Budget:
        {budget_breakdown['over_budget_amount']} {currency}

        Budget Utilization:
        {budget_breakdown['utilization_percentage']}%

        Within Budget:
        {budget_breakdown['within_budget']}

        Category Estimates:
        {budget_estimates}
        """

    else:

        budget_context = f"""
        Budget: {budget} {currency}

        Budget calculation is incomplete.

        Known estimates:
        {budget_estimates}

        Missing categories:
        {missing_categories}

        Do not assume the trip is affordable.
        """

    # ==========================================
    # STEP 3: REVIEW INSTRUCTIONS
    # ==========================================

    system_prompt = """
    You are TravelGenie's itinerary quality reviewer.

    Evaluate the proposed itinerary using these criteria:

    1. Trip duration and completeness.
    2. Alignment with user preferences.
    3. Realistic daily schedules.
    4. Geographic and transportation feasibility.
    5. Accommodation and travel assumptions.
    6. Budget consistency.
    7. Safety and practical travel information.
    8. Unsupported factual claims.

    BUDGET RULES:

    - The supplied Python budget calculation is authoritative.
    - Never recalculate or invent budget totals.
    - Do not use conflicting amounts from itinerary text.
    - If Python reports an over-budget trip, identify it.
    - Do not approve an over-budget trip as financially feasible.
    - Do not demand that the itinerary fit the budget if the
      user explicitly permits a higher-cost alternative.
    - If budget estimates are incomplete, identify this limitation.

    IMPORTANT:

    Do not reject a preliminary itinerary solely because:
    - Exact flight numbers are unavailable.
    - Bookings have not been made.
    - Exact travel dates are not finalized.
    - Visa documents have not yet been submitted.

    Do not demand unnecessary information.

    Identify genuinely important problems.

    APPROVAL:

    Approve when the itinerary is sufficiently complete,
    realistic and consistent with available information.

    If the trip exceeds budget, distinguish itinerary quality
    from financial feasibility in your feedback.

    OUTPUT FORMAT:

    Return valid JSON containing exactly:

    {
        "approved": true,
        "feedback": "Your review feedback"
    }

    The approved field must be a boolean.
    The feedback field must be a string.
    """

    # ==========================================
    # STEP 4: REVIEW ITINERARY
    # ==========================================

    itinerary = str(
        state.get("itinerary", "")
    )[:6500]

    user_input = f"""
    USER REQUEST:
    {state.get('user_request')}

    DESTINATION:
    {state.get('destination')}

    TRAVEL DATES:
    {state.get('travel_dates')}

    TRAVELLERS:
    {state.get('travellers')}

    USER PREFERENCES:
    {state.get('preferences')}

    {budget_context}

    DESTINATION RESEARCH:
    {str(state.get('destination_research', ''))[:1000]}

    FLIGHT RESEARCH:
    {str(state.get('flight_research', ''))[:700]}

    HOTEL RESEARCH:
    {str(state.get('hotel_research', ''))[:700]}

    ITINERARY TO REVIEW:
    {itinerary}

    REVISION NUMBER:
    {state.get('revision_count', 0)}

    Review the itinerary carefully.
    """

    decision = structured_llm.invoke([
        ("system", system_prompt),
        ("human", user_input)
    ])

    # ==========================================
    # STEP 5: STORE REVIEW RESULT
    # ==========================================

    status = (
        "approved"
        if decision.approved
        else "revise"
    )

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
# AGENT 7: FINAL PLAN GENERATOR
# ==========================================

def final_plan_agent(state):

    print("\nTravelGenie is generating the final plan...")

    prompt = """
    You are TravelGenie's final travel plan generator.

    Create a complete, practical and personalized travel plan.

    Follow this structure:

    1. Trip Overview
    2. Destination Highlights
    3. Flight Information
    4. Accommodation Recommendations
    5. Complete Day-wise Itinerary
    6. Travel Tips and Safety
    7. Review and Recommendations

    IMPORTANT REQUIREMENTS:

    - Follow the requested trip duration.
    - Include every requested travel day.
    - Use the supplied destination, flight and hotel research.
    - Clearly distinguish estimates from verified information.
    - Mention missing information and uncertainties.
    - Never invent hotel bookings, flight availability or prices.
    - Never claim bookings have been made.
    - Do not invent personal preferences.
    - Include practical travel and safety recommendations.
    - Address the reviewer's reasonable feedback.

    BUDGET RULE:

    A separate Python calculation engine generates the official
    budget breakdown.

    Do not calculate, estimate, modify or invent budget totals.
    Do not create an alternative budget table.
    Do not contradict the supplied budget information.

    You may discuss budget-saving recommendations, but do not
    claim that the trip fits the budget unless the supplied
    Python calculation confirms it.

    Produce a detailed but readable response.
    """

    # ==========================================
    # STEP 1: COLLECT STRUCTURED BUDGET DATA
    # ==========================================

    budget = state.get("budget")
    currency = state.get("currency", "INR")

    budget_breakdown = state.get("budget_breakdown")
    budget_estimates = state.get("budget_estimates", {})

    missing_categories = state.get(
        "budget_missing_categories", []
    )

    estimate_complete = state.get(
        "budget_estimate_complete", False
    )

    # ==========================================
    # STEP 2: PREPARE VERIFIED PYTHON BUDGET
    # ==========================================

    budget_report = []

    budget_report.append("\n# Official Budget Breakdown")
    budget_report.append(
        "\nAll totals below are calculated by TravelGenie's "
        "Python budget engine."
    )

    budget_report.append(
        f"\n**User's Total Budget:** {currency} {budget:,.2f}"
    )

    budget_report.append("\n### Expense Estimates")

    for category, amount in budget_estimates.items():

        category_name = category.replace("_", " ").title()

        if amount is None:
            amount_text = "Not available"
        else:
            amount_text = f"{currency} {amount:,.2f}"

        budget_report.append(
            f"- {category_name}: {amount_text}"
        )

    # ==========================================
    # STEP 3: COMPLETE BUDGET
    # ==========================================

    if budget_breakdown:

        budget_report.append("\n### Python Calculation Results")

        budget_report.append(
            f"- Base Expenses: {currency} "
            f"{budget_breakdown['total_expenses']:,.2f}"
        )

        budget_report.append(
            f"- Contingency Rate: "
            f"{budget_breakdown['contingency_rate'] * 100:.0f}%"
        )

        budget_report.append(
            f"- Contingency Amount: {currency} "
            f"{budget_breakdown['contingency_amount']:,.2f}"
        )

        budget_report.append(
            f"- Total Estimated Cost: {currency} "
            f"{budget_breakdown['total_estimated_cost']:,.2f}"
        )

        budget_report.append(
            f"- Remaining Budget: {currency} "
            f"{budget_breakdown['remaining_budget']:,.2f}"
        )

        budget_report.append(
            f"- Over Budget Amount: {currency} "
            f"{budget_breakdown['over_budget_amount']:,.2f}"
        )

        budget_report.append(
            f"- Budget Utilization: "
            f"{budget_breakdown['utilization_percentage']:.2f}%"
        )

        if budget_breakdown["within_budget"]:

            budget_report.append(
                "\n**Budget Status: WITHIN BUDGET**"
            )

        else:

            budget_report.append(
                "\n**Budget Status: OVER BUDGET**"
            )

            budget_report.append(
                "\nThe current estimated trip cost exceeds "
                "the user's declared budget. Cost reductions "
                "are required."
            )

    # ==========================================
    # STEP 4: INCOMPLETE BUDGET
    # ==========================================

    else:

        known_subtotal = state.get(
            "known_cost_subtotal", 0
        )

        budget_report.append(
            "\n### Budget Calculation Status: INCOMPLETE"
        )

        budget_report.append(
            f"- Known Expense Subtotal: {currency} "
            f"{known_subtotal:,.2f}"
        )

        budget_report.append(
            f"- Missing Categories: {', '.join(missing_categories)}"
        )

        budget_report.append(
            "\nA complete trip cost cannot be calculated "
            "until the missing estimates are available."
        )

        budget_report.append(
            "The known expense subtotal must not be presented "
            "as the final trip cost."
        )

    # ==========================================
    # STEP 5: PREPARE LLM INPUT
    # ==========================================

    user_input = f"""
    USER REQUEST:
    {state.get('user_request')}

    TRIP DETAILS:
    Origin: {state.get('origin')}
    Destination: {state.get('destination')}
    Travel Dates: {state.get('travel_dates')}
    Travellers: {state.get('travellers')}
    Budget: {budget} {currency}
    Preferences: {state.get('preferences')}

    DESTINATION RESEARCH:
    {str(state.get('destination_research', ''))[:1500]}

    FLIGHT RESEARCH:
    {str(state.get('flight_research', ''))[:1000]}

    HOTEL RESEARCH:
    {str(state.get('hotel_research', ''))[:1000]}

    ITINERARY:
    {str(state.get('itinerary', ''))[:6500]}

    REVIEW:
    {state.get('review')}

    REVIEW FEEDBACK:
    {state.get('review_feedback')}

    BUDGET INFORMATION:
    The official budget breakdown will be appended separately
    by Python. Do not generate another budget calculation.

    Generate the travel plan following the requested structure.
    """

    # ==========================================
    # STEP 6: GENERATE NON-BUDGET CONTENT
    # ==========================================

    llm = get_llm(max_tokens=3500)

    response = llm.invoke([
        ("system", prompt),
        ("human", user_input)
    ])

    travel_content = response.content or (
        "Unable to generate the travel recommendations."
    )

    # ==========================================
    # STEP 7: APPEND PYTHON-GENERATED BUDGET
    # ==========================================

    final_plan = (
        travel_content
        + "\n\n"
        + "\n".join(budget_report)
    )

    print("Final plan generated.")
    print("Final plan length:", len(final_plan))

    return {
        "final_plan": final_plan
    }