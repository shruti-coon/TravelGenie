import { useState } from "react";
import PlanTrip from "./pages/PlanTrip";
import Sidebar from "./components/Sidebar";
import Header from "./components/Header";
import Dashboard from "./pages/Dashboard";

import "./App.css";

function App() {
  const [activePage, setActivePage] = useState("Dashboard");

  return (
    <div className="app-container">
      <Sidebar
        activePage={activePage}
        setActivePage={setActivePage}
      />

      <main className="main-content">
        <Header />

        <div className="page-content">
          {activePage === "Dashboard" ? (
         <Dashboard />
          ) : activePage === "Plan a Trip" ? (
         <PlanTrip />
        ) : (
          <div className="coming-soon">
         <h2>{activePage}</h2>
        <p>This section is coming soon!</p>
      </div>
        )}
        </div>
      </main>
    </div>
  );
}

export default App;