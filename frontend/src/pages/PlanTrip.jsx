import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import {
  MapPin,
  CalendarDays,
  Users,
  Wallet,
  Sparkles,
  Mountain,
  Utensils,
  Landmark,
  Camera,
  Waves,
  Cpu,
  LoaderCircle,
  ArrowRight,
  Plane,
} from "lucide-react";

import "./PlanTrip.css";

// Travel preferences
const preferences = [
  { name: "Adventure", icon: Mountain },
  { name: "Nature", icon: Waves },
  { name: "Food", icon: Utensils },
  { name: "Culture", icon: Landmark },
  { name: "Sightseeing", icon: Camera },
  { name: "Technology", icon: Cpu },
];

function PlanTrip() {
  // Form data
  const [formData, setFormData] = useState({
    origin: "",
    destination: "",
    departureDate: "",
    returnDate: "",
    travellers: 1,
    budget: "",
    currency: "INR",
    preferences: [],
    specialRequirements: "",
  });

  // Application states
  const [loading, setLoading] = useState(false);
  const [tripResult, setTripResult] = useState(null);
  const [error, setError] = useState("");

  const today = new Date().toLocaleDateString("en-CA");

  // Handle input changes
  const handleChange = (e) => {
    const { name, value } = e.target;

    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  // Handle preference selection
  const togglePreference = (preference) => {
    setFormData((prev) => ({
      ...prev,
      preferences: prev.preferences.includes(preference)
        ? prev.preferences.filter((item) => item !== preference)
        : [...prev.preferences, preference],
    }));
  };

  // Submit trip request
  const handleSubmit = async (e) => {
    e.preventDefault();

    setError("");
    setTripResult(null);

    // Validation
    if (
      !formData.origin.trim() ||
      !formData.destination.trim() ||
      !formData.departureDate ||
      !formData.returnDate ||
      !formData.budget
    ) {
      setError("Please fill in all required fields.");
      return;
    }

    if (Number(formData.budget) <= 0) {
      setError("Please enter a valid budget.");
      return;
    }

    if (Number(formData.travellers) < 1) {
      setError("At least one traveller is required.");
      return;
    }

    if (formData.origin.trim().toLowerCase() ===
        formData.destination.trim().toLowerCase()) {
      setError("Origin and destination cannot be the same.");
      return;
    }

    if (
      new Date(formData.returnDate) <
      new Date(formData.departureDate)
    ) {
      setError("Return date cannot be before departure date.");
      return;
    }

    setLoading(true);

    try {
      // Send request to FastAPI
      const response = await fetch(
        "http://127.0.0.1:8000/api/plan",
        {
          method: "POST",

          headers: {
            "Content-Type": "application/json",
          },

          body: JSON.stringify({
            ...formData,
            origin: formData.origin.trim(),
            destination: formData.destination.trim(),
            travellers: Number(formData.travellers),
            budget: Number(formData.budget),
          }),
        }
      );

      let data;

      try {
        data = await response.json();
      } catch {
        throw new Error("Invalid response received from the server.");
      }

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Unable to generate your trip."
        );
      }

      if (!data.success) {
        throw new Error(
          data.message || "Trip generation failed."
        );
      }

      // Save generated trip
      setTripResult(data);

    } catch (err) {
      console.error("TravelGenie API Error:", err);

      setError(
        err.message || "Unable to connect to the backend."
      );

    } finally {
      setLoading(false);
    }
  };

  // Reset form and results
  const handleReset = () => {
    setFormData({
      origin: "",
      destination: "",
      departureDate: "",
      returnDate: "",
      travellers: 1,
      budget: "",
      currency: "INR",
      preferences: [],
      specialRequirements: "",
    });

    setTripResult(null);
    setError("");
  };

  const budget = tripResult?.budget_breakdown;

  return (
    <div className="planner-page">

      {/* HERO SECTION */}

      <section className="planner-hero">

        <div className="planner-hero-content">

          <span className="planner-tag">
            <Sparkles size={16} />
            YOUR PERSONAL AI TRAVEL ASSISTANT
          </span>

          <h1>
            Plan your next
            <span> adventure.</span>
          </h1>

          <p>
            Tell us where you want to go. TravelGenie will
            coordinate its AI agents to create your personalized
            travel experience.
          </p>

        </div>

        <div className="planner-hero-icon">
          <Plane size={85} />
        </div>

      </section>


      {/* TRIP FORM */}

      <section className="planner-form-container">

        <div className="planner-section-heading">

          <div>
            <span className="planner-tag">
              LET'S GET STARTED
            </span>

            <h2>Tell us about your trip</h2>

            <p>
              Enter your travel details to generate your itinerary.
            </p>
          </div>

        </div>


        <form onSubmit={handleSubmit}>

          {/* DESTINATIONS */}

          <div className="planner-form-grid">

            <div className="planner-input-group">

              <label>
                <MapPin size={17} />
                Starting Location
              </label>

              <input
                type="text"
                name="origin"
                placeholder="e.g. Delhi"
                value={formData.origin}
                onChange={handleChange}
                required
              />

            </div>


            <div className="planner-input-group">

              <label>
                <MapPin size={17} />
                Destination
              </label>

              <input
                type="text"
                name="destination"
                placeholder="e.g. Jaipur"
                value={formData.destination}
                onChange={handleChange}
                required
              />

            </div>


            {/* DEPARTURE DATE */}

            <div className="planner-input-group">

              <label>
                <CalendarDays size={17} />
                Departure Date
              </label>

              <input
                type="date"
                name="departureDate"
                min={today}
                value={formData.departureDate}
                onChange={handleChange}
                required
              />

            </div>


            {/* RETURN DATE */}

            <div className="planner-input-group">

              <label>
                <CalendarDays size={17} />
                Return Date
              </label>

              <input
                type="date"
                name="returnDate"
                min={formData.departureDate || today}
                value={formData.returnDate}
                onChange={handleChange}
                required
              />

            </div>


            {/* TRAVELLERS */}

            <div className="planner-input-group">

              <label>
                <Users size={17} />
                Number of Travellers
              </label>

              <input
                type="number"
                name="travellers"
                min="1"
                max="50"
                value={formData.travellers}
                onChange={handleChange}
                required
              />

            </div>


            {/* BUDGET */}

            <div className="planner-input-group">

              <label>
                <Wallet size={17} />
                Total Budget
              </label>

              <div className="budget-input-wrapper">

                <input
                  type="number"
                  name="budget"
                  placeholder="Enter your budget"
                  min="1"
                  value={formData.budget}
                  onChange={handleChange}
                  required
                />

                <select
                  name="currency"
                  value={formData.currency}
                  onChange={handleChange}
                >
                  <option value="INR">INR ₹</option>
                  <option value="USD">USD $</option>
                  <option value="EUR">EUR €</option>
                  <option value="GBP">GBP £</option>
                </select>

              </div>

            </div>

          </div>


          {/* PREFERENCES */}

          <div className="planner-preferences">

            <h3>
              <Sparkles size={19} />
              What interests you?
            </h3>

            <p>
              Select the experiences you would like to include.
            </p>

            <div className="preference-grid">

              {preferences.map((item) => {

                const Icon = item.icon;

                const selected =
                  formData.preferences.includes(item.name);

                return (
                  <button
                    type="button"
                    key={item.name}
                    className={`preference-card ${
                      selected ? "selected" : ""
                    }`}
                    onClick={() =>
                      togglePreference(item.name)
                    }
                  >

                    <Icon size={22} />

                    <span>{item.name}</span>

                  </button>
                );
              })}

            </div>

          </div>


          {/* SPECIAL REQUIREMENTS */}

          <div className="planner-input-group special-requirements">

            <label>
              Additional Requirements
            </label>

            <textarea
              name="specialRequirements"
              placeholder="Tell us about your preferences, dietary requirements, accommodation choices, or anything else..."
              rows="4"
              value={formData.specialRequirements}
              onChange={handleChange}
            />

          </div>


          {/* ERROR MESSAGE */}

          {error && (

            <div className="api-error">

              <strong>Something went wrong</strong>

              <p>{error}</p>

            </div>

          )}


          {/* SUBMIT BUTTON */}

          <div className="planner-actions">

            <button
              type="button"
              className="reset-trip-button"
              onClick={handleReset}
              disabled={loading}
            >
              Reset
            </button>


            <button
              type="submit"
              className="generate-trip-button"
              disabled={loading}
            >

              {loading ? (

                <>
                  <LoaderCircle
                    size={20}
                    className="loading-spinner"
                  />

                  Generating Your Trip...

                </>

              ) : (

                <>
                  <Sparkles size={19} />

                  Generate My Trip

                  <ArrowRight size={19} />
                </>

              )}

            </button>

          </div>

        </form>

      </section>


      {/* AI GENERATED RESULTS */}

      {tripResult && (

        <section className="trip-result">

          {/* RESULT HEADER */}

          <div className="result-header">

            <div>

              <span className="planner-tag">
                <Sparkles size={15} />
                YOUR AI-GENERATED JOURNEY
              </span>

              <h2>Your trip is ready!</h2>

              <p>
                {formData.origin} → {formData.destination}
              </p>

            </div>

            <span
              className={`result-status ${
                budget?.within_budget
                  ? "within-budget"
                  : "over-budget"
              }`}
            >
              {budget?.within_budget
                ? "Within Budget"
                : "Over Budget"}
            </span>

          </div>


          {/* BUDGET CARDS */}

          {budget && (

            <div className="result-budget">

              <div>

                <span>Your Budget</span>

                <h3>
                  {budget.currency}{" "}
                  {Number(budget.total_budget).toLocaleString("en-IN")}
                </h3>

              </div>


              <div>

                <span>Estimated Cost</span>

                <h3>
                  {budget.currency}{" "}
                  {Number(budget.total_estimated_cost).toLocaleString("en-IN")}
                </h3>

              </div>


              <div>

                <span>Remaining Budget</span>

                <h3>
                  {budget.currency}{" "}
                  {Number(budget.remaining_budget).toLocaleString("en-IN")}
                </h3>

              </div>

            </div>

          )}


          {/* BUDGET WARNING */}

          {budget && !budget.within_budget && (

            <div className="budget-warning">

              <strong>Budget Alert</strong>

              <p>
                Your estimated trip cost exceeds your available
                budget by{" "}
                {budget.currency}{" "}
                {Number(
                  budget.over_budget_amount
                ).toLocaleString("en-IN")}.

                Consider adjusting your travel budget or expenses.
              </p>

            </div>

          )}


          {/* FINAL ITINERARY */}

          <div className="result-content">

            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {tripResult.final_plan ||
                tripResult.itinerary ||
                "No itinerary was returned."}
            </ReactMarkdown>

          </div>

        </section>

      )}

    </div>
  );
}

export default PlanTrip;