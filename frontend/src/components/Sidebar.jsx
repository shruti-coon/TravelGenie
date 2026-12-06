import {
  LayoutDashboard,
  Plane,
  Map,
  Wallet,
  Bookmark,
  Settings,
  Compass,
} from "lucide-react";

const menuItems = [
  { name: "Dashboard", icon: LayoutDashboard },
  { name: "Plan a Trip", icon: Plane },
  { name: "My Trips", icon: Map },
  { name: "Itinerary", icon: Compass },
  { name: "Budget", icon: Wallet },
  { name: "Saved Places", icon: Bookmark },
];

function Sidebar({ activePage, setActivePage }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-icon">
          <Plane size={22} />
        </div>
        <span>Travel<span className="brand-highlight">Genie</span></span>
      </div>

      <div className="sidebar-label">MENU</div>

      <nav className="sidebar-nav">
        {menuItems.map((item) => {
          const Icon = item.icon;

          return (
            <button
              key={item.name}
              className={`nav-item ${
                activePage === item.name ? "active" : ""
              }`}
              onClick={() => setActivePage(item.name)}
            >
              <Icon size={19} />
              <span>{item.name}</span>
            </button>
          );
        })}
      </nav>

      <div className="sidebar-bottom">
        <button className="nav-item">
          <Settings size={19} />
          <span>Settings</span>
        </button>

        <div className="sidebar-profile">
          <div className="profile-avatar">S</div>
          <div>
            <p className="profile-name">Traveler</p>
            <p className="profile-role">Free Account</p>
          </div>
        </div>
      </div>
    </aside>
  );
}

export default Sidebar;