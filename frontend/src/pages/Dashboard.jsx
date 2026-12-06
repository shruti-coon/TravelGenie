import {
  Plane,
  MapPin,
  Wallet,
  Bookmark,
  Plus,
  ArrowUpRight,
  CalendarDays,
  Clock,
} from "lucide-react";

import {
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Tooltip,
} from "recharts";

import StatCard from "../components/StatCard";

const budgetData = [
  { name: "Flights", value: 100000 },
  { name: "Hotels", value: 40000 },
  { name: "Food", value: 40000 },
  { name: "Activities", value: 10000 },
  { name: "Transport", value: 5000 },
];

const chartColors = [
  "#536Dfe",
  "#8055DC",
  "#D76EAF",
  "#77A9EF",
  "#B6A1F5",
];

function Dashboard() {
  return (
    <div className="dashboard">

      {/* Welcome Section */}
      <section className="welcome-section">
        <div>
          <p className="welcome-label">YOUR TRAVEL SPACE</p>
          <h1>Explore the world, one trip at a time.</h1>
          <p className="welcome-description">
            Plan smarter journeys with your personal AI travel assistant.
          </p>

          <button className="primary-button">
            <Plus size={18} />
            Plan a new trip
          </button>
        </div>

        <div className="welcome-decoration">
          <Plane size={75} strokeWidth={1} />
          <span>YOUR NEXT ADVENTURE AWAITS</span>
        </div>
      </section>

      {/* Statistics */}
      <section className="stats-grid">
        <StatCard
          title="Total Trips"
          value="04"
          subtitle="Your travel collection"
          icon={Plane}
          color="teal"
        />

        <StatCard
          title="Planned Budget"
          value="₹1.5L"
          subtitle="Across your trips"
          icon={Wallet}
          color="orange"
        />

        <StatCard
          title="Saved Places"
          value="12"
          subtitle="Places on your wishlist"
          icon={Bookmark}
          color="purple"
        />

        <StatCard
          title="Destinations"
          value="06"
          subtitle="Cities to explore"
          icon={MapPin}
          color="blue"
        />
      </section>

      {/* Main Dashboard Grid */}
      <section className="dashboard-grid">

        {/* Recent Trips */}
        <div className="panel recent-trips">
          <div className="panel-heading">
            <div>
              <h2>Recent Trips</h2>
              <p>Your upcoming adventures</p>
            </div>

            <button className="text-button">
              View all <ArrowUpRight size={16} />
            </button>
          </div>

          <div className="trip-card">
            <div className="trip-image japan-image">
              <span>UPCOMING</span>
            </div>

            <div className="trip-details">
              <div>
                <h3>Japan Adventure</h3>
                <p><MapPin size={14} /> Tokyo, Japan</p>
              </div>

              <div className="trip-meta">
                <span><CalendarDays size={15} /> April 2027</span>
                <span><Clock size={15} /> 5 Days</span>
              </div>
            </div>

            <button className="view-trip-button">
              View Plan <ArrowUpRight size={15} />
            </button>
          </div>

          <div className="empty-trip">
            <p>More adventures are waiting to be planned.</p>
          </div>
        </div>

        {/* Budget Chart */}
        <div className="panel budget-panel">
          <div className="panel-heading">
            <div>
              <h2>Budget Overview</h2>
              <p>Japan trip · Estimated expenses</p>
            </div>

            <Wallet size={20} className="panel-icon" />
          </div>

          <div className="chart-container">
            <ResponsiveContainer width="100%" height={210}>
              <PieChart>
                <Pie
                  data={budgetData}
                  dataKey="value"
                  nameKey="name"
                  cx="50%"
                  cy="50%"
                  innerRadius={62}
                  outerRadius={88}
                  paddingAngle={3}
                >
                  {budgetData.map((entry, index) => (
                    <Cell
                      key={entry.name}
                      fill={chartColors[index]}
                    />
                  ))}
                </Pie>

                <Tooltip
                  formatter={(value) =>
                    `₹${value.toLocaleString("en-IN")}`
                  }
                />
              </PieChart>
            </ResponsiveContainer>

            <div className="chart-center">
              <span>ESTIMATED COST</span>
              <strong>₹2.14L</strong>
            </div>
          </div>

          <div className="budget-legend">
            {budgetData.map((item, index) => (
              <div className="legend-item" key={item.name}>
                <span
                  className="legend-dot"
                  style={{ backgroundColor: chartColors[index] }}
                ></span>

                <span>{item.name}</span>

                <strong>
                  ₹{(item.value / 1000).toFixed(0)}k
                </strong>
              </div>
            ))}
          </div>

          <p className="budget-note">
            Demo figures based on sample TravelGenie budget data.
            Actual estimates will come from the backend.
          </p>
        </div>
      </section>

      {/* Quick Actions */}
      <section className="quick-actions-section">
        <div className="panel-heading">
          <div>
            <h2>Quick Actions</h2>
            <p>What would you like to do today?</p>
          </div>
        </div>

        <div className="quick-actions">
          <button className="action-card">
            <div className="action-icon teal">
              <Plane size={21} />
            </div>
            <div>
              <h3>Plan a Trip</h3>
              <p>Create your next adventure</p>
            </div>
            <ArrowUpRight size={18} />
          </button>

          <button className="action-card">
            <div className="action-icon orange">
              <Wallet size={21} />
            </div>
            <div>
              <h3>Check Budget</h3>
              <p>Manage travel expenses</p>
            </div>
            <ArrowUpRight size={18} />
          </button>

          <button className="action-card">
            <div className="action-icon purple">
              <MapPin size={21} />
            </div>
            <div>
              <h3>Explore Places</h3>
              <p>Discover new destinations</p>
            </div>
            <ArrowUpRight size={18} />
          </button>
        </div>
      </section>

    </div>
  );
}

export default Dashboard;