from backend.agents import call_agent

response = call_agent(
    "You are a helpful travel assistant.",
    "Suggest three interesting places to visit in Tokyo."
)

print(response)