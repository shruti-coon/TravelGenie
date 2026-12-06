from langgraph.graph import StateGraph, START, END

from backend.state import TravelState

from backend.agents import (
    destination_agent,
    flight_agent,
    hotel_agent,
    budget_agent,
    itinerary_agent,
    review_agent,
    itinerary_revision_agent,
    final_plan_agent
)


# Maximum number of itinerary revisions
MAX_REVISIONS = 2


# ==========================================
# CONDITIONAL ROUTING
# ==========================================

def review_router(state):

    status = state.get("review_status", "revise")

    revision_count = state.get("revision_count", 0)

    if status == "approved":
        print("Itinerary approved!")
        return "approved"

    if revision_count >= MAX_REVISIONS:
        print("Maximum revisions reached. Proceeding to final plan.")
        return "max_revisions"

    print("Itinerary needs improvement.")
    return "revise"


# ==========================================
# BUILD TRAVEL GRAPH
# ==========================================

def build_travel_graph():

    workflow = StateGraph(TravelState)

    # Register nodes
    workflow.add_node("destination", destination_agent)
    workflow.add_node("flight", flight_agent)
    workflow.add_node("hotel", hotel_agent)

    workflow.add_node("budget", budget_agent)
    workflow.add_node("itinerary", itinerary_agent)
    workflow.add_node("review", review_agent)

    workflow.add_node("revise", itinerary_revision_agent)

    workflow.add_node("final", final_plan_agent)

    # Parallel research
    workflow.add_edge(START, "destination")
    workflow.add_edge(START, "flight")
    workflow.add_edge(START, "hotel")

    # Synchronize research results
    workflow.add_edge(
        ["destination", "flight", "hotel"],
        "budget"
    )

    # Planning and review
    workflow.add_edge("budget", "itinerary")
    workflow.add_edge("itinerary", "review")

    # Conditional review routing
    workflow.add_conditional_edges(
        "review",
        review_router,
        {
            "approved": "final",
            "revise": "revise",
            "max_revisions": "final"
        }
    )

    # Revision goes back to review
    workflow.add_edge("revise", "review")

    # Finish workflow
    workflow.add_edge("final", END)

    return workflow.compile()


travel_graph = build_travel_graph()