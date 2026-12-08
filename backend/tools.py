import os
import math
from dotenv import load_dotenv
from tavily import TavilyClient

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
# HELPER: VALIDATE COST VALUES
# ==========================================

def validate_amount(value, field_name):
    """
    Validates that a monetary amount is a finite,
    non-negative number.
    """

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{field_name} must be a number.")

    if not math.isfinite(value):
        raise ValueError(f"{field_name} must be a finite number.")

    if value < 0:
        raise ValueError(f"{field_name} cannot be negative.")

    return float(value)


# ==========================================
# TOOL 2: BUDGET CALCULATOR
# ==========================================

def calculate_budget(
    total_budget: float,
    expenses: dict,
    contingency_rate: float = 0.10,
    currency: str = "INR"
):
    """
    Calculates the complete trip budget.

    Includes:
    - Total base expenses
    - Contingency reserve
    - Final estimated cost
    - Remaining budget or overrun
    - Budget utilization percentage
    - Budget feasibility
    """

    total_budget = validate_amount(
        total_budget,
        "Total budget"
    )

    contingency_rate = validate_amount(
        contingency_rate,
        "Contingency rate"
    )

    if contingency_rate > 1:
        raise ValueError(
            "Contingency rate must be between 0 and 1."
        )

    if not isinstance(expenses, dict):
        raise TypeError("Expenses must be provided as a dictionary.")

    validated_expenses = {}

    for category, amount in expenses.items():

        if not isinstance(category, str) or not category.strip():
            raise ValueError("Expense categories must have valid names.")

        validated_expenses[category] = validate_amount(
            amount,
            category
        )

    # Calculate base expenses
    total_expenses = sum(validated_expenses.values())

    # Calculate contingency reserve
    contingency_amount = total_expenses * contingency_rate

    # Calculate final estimated cost
    total_estimated_cost = total_expenses + contingency_amount

    # Remaining budget (negative means over budget)
    remaining_budget = total_budget - total_estimated_cost

    # Budget utilization
    utilization_percentage = (
        (total_estimated_cost / total_budget) * 100
        if total_budget > 0
        else 0
    )

    return {
        "currency": currency,
        "total_budget": round(total_budget, 2),
        "expenses": validated_expenses,
        "total_expenses": round(total_expenses, 2),
        "contingency_rate": contingency_rate,
        "contingency_amount": round(contingency_amount, 2),
        "total_estimated_cost": round(total_estimated_cost, 2),
        "remaining_budget": round(remaining_budget, 2),
        "over_budget_amount": round(max(0, -remaining_budget), 2),
        "utilization_percentage": round(utilization_percentage, 2),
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
    Organizes estimated travel costs into categories.

    These are estimates supplied by the research/planning
    process, not confirmed booking prices.
    """

    expenses = {
        "flights": validate_amount(flight_cost, "Flight cost"),
        "hotels": validate_amount(hotel_cost, "Hotel cost"),
        "food": validate_amount(food_cost, "Food cost"),
        "activities": validate_amount(activity_cost, "Activity cost"),
        "local_transport": validate_amount(
            local_transport_cost,
            "Local transport cost"
        )
    }

    total_estimated_cost = sum(expenses.values())

    return {
        "expenses": expenses,
        "total_estimated_cost": round(total_estimated_cost, 2)
    }