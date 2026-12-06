import os
from dotenv import load_dotenv
from tavily import TavilyClient

# Load environment variables from .env
load_dotenv()


# ==========================================
# TOOL 1: WEB SEARCH
# ==========================================

def search_web(query: str):

    """
    Searches the web for travel-related information.
    """

    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        raise ValueError("TAVILY_API_KEY is missing in your .env file.")

    client = TavilyClient(api_key=api_key)

    try:
        response = client.search(
            query=query,
            max_results=3
        )

        results = response.get("results", [])

        formatted_results = []

        for result in results:
            formatted_results.append({
                "title": result.get("title"),
                "url": result.get("url"),
                "content": result.get("content", "")[:600]
            })

        return formatted_results

    except Exception as error:
        raise RuntimeError(f"Web search failed: {error}")


# ==========================================
# TOOL 2: BUDGET CALCULATOR
# ==========================================

def calculate_budget(total_budget: float, expenses: dict):

    """
    Calculates total expenses and remaining budget.
    """

    total_expenses = sum(expenses.values())

    remaining_budget = total_budget - total_expenses

    return {
        "total_budget": total_budget,
        "total_expenses": total_expenses,
        "remaining_budget": remaining_budget,
        "within_budget": remaining_budget >= 0
    }


# ==========================================
# TOOL 3: TRAVEL EXPENSE ESTIMATOR
# ==========================================

def estimate_travel_expenses(
    flight_cost: float,
    hotel_cost: float,
    food_cost: float,
    activity_cost: float,
    local_transport_cost: float
):

    """
    Estimates the overall cost of a trip.
    """

    expenses = {
        "flights": flight_cost,
        "hotels": hotel_cost,
        "food": food_cost,
        "activities": activity_cost,
        "local_transport": local_transport_cost
    }

    return {
        "expenses": expenses,
        "total_estimated_cost": sum(expenses.values())
    }