from typing import TypedDict, List


class TravelState(TypedDict, total=False):

    # User Information
    user_request: str
    origin: str
    destination: str
    travel_dates: str
    travellers: int
    budget: float
    currency: str
    preferences: List[str]

    # Research Results
    destination_research: str
    flight_research: str
    hotel_research: str

    # Planning Results
    budget_analysis: str
    itinerary: str
    review: str
    final_plan: str