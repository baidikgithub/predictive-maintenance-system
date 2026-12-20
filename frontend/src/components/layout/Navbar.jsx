import { Link, useLocation } from 'react-router-dom'
import { useApp } from '../../context/AppContext'
import { formatTime } from '../../utils/formatters'

const TITLES = [
  [/^\/$/, 'Fleet overview'],
  [/^\/machines\/\d+/, 'Machine details'],
  [/^\/machines/, 'Machines'],
  [/^\/predict/, 'Failure prediction'],
  [/^\/alerts/, 'Alerts'],
]

export default function Navbar() {
  const { pathname } = useLocation()
  const { openAlertCount, apiOnline, lastUpdated } = useApp()
  const title = TITLES.find(([re]) => re.test(pathname))?.[1] || 'Predictive Maintenance'

  return (
    <header className="navbar">
      <h2>{title}</h2>
      <div className="navbar-right">
        <span className="live-indicator">
          <span className={`live-dot ${apiOnline ? '' : 'offline'}`} />
          {apiOnline ? `Live · updated ${formatTime(lastUpdated)}` : 'API offline'}
        </span>
        <Link to="/alerts" className="bell" aria-label={`${openAlertCount} open alerts`}>
          🔔
          {openAlertCount > 0 && <span className="badge">{openAlertCount}</span>}
        </Link>
      </div>
    </header>
  )
}
