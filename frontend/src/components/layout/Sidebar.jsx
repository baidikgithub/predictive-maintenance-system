import { NavLink } from 'react-router-dom'
import { useApp } from '../../context/AppContext'

const LINKS = [
  { to: '/', label: 'Dashboard', icon: '▦', end: true },
  { to: '/machines', label: 'Machines', icon: '⚙' },
  { to: '/predict', label: 'Predict', icon: '◎' },
  { to: '/alerts', label: 'Alerts', icon: '⚠', count: true },
]

export default function Sidebar() {
  const { openAlertCount } = useApp()
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="logo">PM</div>
        <div>
          <strong>PredictiveMaint</strong>
          <span>Failure prediction</span>
        </div>
      </div>
      <nav>
        {LINKS.map((link) => (
          <NavLink key={link.to} to={link.to} end={link.end}>
            <span className="nav-icon" aria-hidden="true">
              {link.icon}
            </span>
            {link.label}
            {link.count && openAlertCount > 0 && <span className="nav-count">{openAlertCount}</span>}
          </NavLink>
        ))}
      </nav>
      <div className="sidebar-footer">
        <a href="/docs" target="_blank" rel="noreferrer" style={{ color: 'inherit' }}>
          API docs ↗
        </a>
      </div>
    </aside>
  )
}
