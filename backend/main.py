from backend.graph import travel_graph


def main():

    print("\n===================================")
    print("       WELCOME TO TRAVELGENIE")
    print("   Your Intelligent AI Travel Planner")
    print("===================================\n")

    # User travel requirements
    user_input = {

        "user_request": "Plan a 5-day trip to Japan",

        "origin": "Delhi",

        "destination": "Japan",

        "travel_dates": "April 2027",

        "travellers": 2,

        "budget": 150000,

        "currency": "INR",

        "preferences": [
            "Anime",
            "Technology",
            "Nature",
            "Japanese Culture"
        ]
    }

    print("Generating your personalized travel plan...\n")

    # Execute LangGraph workflow
    result = travel_graph.invoke(user_input)

    # Display final result
    print("\n===================================")
    print("          YOUR TRAVEL PLAN")
    print("===================================\n")

    print("DEBUG: Available result keys:", list(result.keys()))

    final_plan = result.get("final_plan")

    if final_plan:
      print(final_plan)
    else:
      print("\nERROR: Final plan is empty or missing.")


if __name__ == "__main__":
    main()