import { Search, Bell, ChevronDown } from "lucide-react";

function Header() {
  return (
    <header className="top-header">
      <div className="header-search">
        <Search size={18} />
        <input
          type="text"
          placeholder="Search destinations, trips..."
        />
      </div>

      <div className="header-right">
        <button className="notification-button">
          <Bell size={19} />
          <span className="notification-dot"></span>
        </button>

        <div className="header-profile">
          <div className="profile-avatar">S</div>
          <span>Traveler</span>
          <ChevronDown size={16} />
        </div>
      </div>
    </header>
  );
}

export default Header;