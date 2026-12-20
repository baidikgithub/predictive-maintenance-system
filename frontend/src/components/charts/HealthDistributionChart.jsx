import { STATUS } from '../../utils/constants'

const ORDER = ['critical', 'warning', 'healthy', 'unknown']

/** Machines per health status, as labelled horizontal bars (icon + label + count). */
export default function HealthDistributionChart({ counts }) {
  const total = Object.values(counts).reduce((a, b) => a + b, 0) || 1
  return (
    <div className="health-bars">
      {ORDER.filter((s) => s !== 'unknown' || counts.unknown > 0).map((status) => {
        const meta = STATUS[status]
        const n = counts[status] || 0
        return (
          <div className="health-row" key={status} title={`${meta.label}: ${n} of ${total} machines`}>
            <span className={`status-badge status-${status}`} style={{ justifySelf: 'start' }}>
              <span className="icon" aria-hidden="true">
                {meta.icon}
              </span>
              {meta.label}
            </span>
            <div className="bar">
              <div style={{ width: `${(n / total) * 100}%`, background: meta.color }} />
            </div>
            <span className="count">{n}</span>
          </div>
        )
      })}
    </div>
  )
}
