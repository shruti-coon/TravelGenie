from langgraph.graph import StateGraph, START, END

from backend.state import TravelState

from backend.agents import (
    destination_agent,
    flight_agent,
    hotel_agent,
    budget_agent,
    itinerary_agent,
    review_agent,
    final_plan_agent
)


def build_travel_graph():

    # Create the workflow
    workflow = StateGraph(TravelState)

    # Register all agents as nodes
    workflow.add_node("destination", destination_agent)
    workflow.add_node("flight", flight_agent)
    workflow.add_node("hotel", hotel_agent)

    workflow.add_node("budget", budget_agent)
    workflow.add_node("itinerary", itinerary_agent)
    workflow.add_node("review", review_agent)
    workflow.add_node("final", final_plan_agent)

    # FAN-OUT: Start three independent research agents
    workflow.add_edge(START, "destination")
    workflow.add_edge(START, "flight")
    workflow.add_edge(START, "hotel")

    # FAN-IN: Wait for all three research agents
    workflow.add_edge(
        ["destination", "flight", "hotel"],
        "budget"
    )

    # Continue the sequential workflow
    workflow.add_edge("budget", "itinerary")
    workflow.add_edge("itinerary", "review")
    workflow.add_edge("review", "final")

    workflow.add_edge("final", END)

    # Compile the graph
    return workflow.compile()


# Create the TravelGenie workflow
travel_graph = build_travel_graph()