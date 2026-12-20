export default function StatCard({ label, value, hint, icon, iconColor }) {
  return (
    <div className="card stat-card">
      <div className="stat-label">{label}</div>
      <div className="stat-value">
        {icon && (
          <span className="stat-icon" style={{ color: iconColor }} aria-hidden="true">
            {icon}
          </span>
        )}
        {value}
      </div>
      {hint && <div className="stat-hint">{hint}</div>}
    </div>
  )
}
