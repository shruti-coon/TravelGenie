from typing import TypedDict, List


class TravelState(TypedDict, total=False):

    # User input
    user_request: str
    origin: str
    destination: str
    travel_dates: str
    travellers: int
    budget: float
    currency: str
    preferences: List[str]

    # Research results
    destination_research: str
    flight_research: str
    hotel_research: str

    # Planning results
    budget_analysis: str
    itinerary: str

    # Structured Budget Information
    budget_estimates: dict
    budget_breakdown: dict
    budget_estimate_complete: bool
    budget_missing_categories: List[str]
    known_cost_subtotal: float
    # Review system
    review: str
    review_status: str
    review_feedback: str
    revision_count: int

    # Final output
    final_plan: str