from datetime import date
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from backend.graph import travel_graph


# Initialize FastAPI
app = FastAPI(
    title="TravelGenie API",
    description="AI-powered multi-agent travel planning API",
    version="1.0.0"
)


# Configure CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Define incoming trip request structure
class TripRequest(BaseModel):

    origin: str = Field(min_length=2)
    destination: str = Field(min_length=2)

    departureDate: date
    returnDate: date

    travellers: int = Field(gt=0, le=30)

    budget: float = Field(gt=0)
    currency: str = "INR"

    preferences: List[str] = Field(default_factory=list)
    specialRequirements: str = ""


# API homepage
@app.get("/")
def home():
    return {
        "message": "Welcome to TravelGenie API",
        "status": "running"
    }


# Health check endpoint
@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "application": "TravelGenie"
    }


# Generate travel plan
@app.post("/api/plan")
async def generate_trip(request: TripRequest):

    # Validate travel dates
    if request.returnDate < request.departureDate:
        raise HTTPException(
            status_code=400,
            detail="Return date cannot be before departure date."
        )

    # Convert frontend data into LangGraph state
    trip_state = {
        "user_request": (
            f"Plan a trip from {request.origin} "
            f"to {request.destination}. "
            f"Additional requirements: {request.specialRequirements}"
        ),

        "origin": request.origin,
        "destination": request.destination,

        "travel_dates": (
            f"{request.departureDate.isoformat()} "
            f"to {request.returnDate.isoformat()}"
        ),

        "travellers": request.travellers,
        "budget": request.budget,
        "currency": request.currency,
        "preferences": request.preferences,
    }

    try:

        print("\nNew TravelGenie trip request received!")
        print(f"Route: {request.origin} → {request.destination}")

        # Execute existing LangGraph workflow
        result = await run_in_threadpool(
            travel_graph.invoke,
            trip_state
        )

        return {
            "success": True,
            "message": "Trip plan generated successfully!",

            "itinerary": result.get("itinerary", ""),
            "final_plan": result.get("final_plan", ""),

            "budget_breakdown": result.get(
                "budget_breakdown", {}
            ),

            "review_status": result.get(
                "review_status", ""
            )
        }

    except Exception as error:

        print(f"TravelGenie API Error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Unable to generate your trip plan. Please try again."
        )