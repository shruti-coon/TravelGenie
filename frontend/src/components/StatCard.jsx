function StatCard({ title, value, subtitle, icon: Icon, color }) {
  return (
    <div className="stat-card">
      <div className={`stat-icon ${color}`}>
        <Icon size={27} strokeWidth={2} />
      </div>

      <div className="stat-info">
        <p className="stat-title">{title}</p>

        <h2>{value}</h2>

        <p className="stat-subtitle">{subtitle}</p>
      </div>
    </div>
  );
}

export default StatCard;