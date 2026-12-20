import { STATUS } from '../../utils/constants'
import { formatPercent } from '../../utils/formatters'

/** Inline failure-probability meter for tables and cards. */
export default function RiskBar({ probability, status }) {
  if (probability === null || probability === undefined) return <span className="muted">—</span>
  const color = (STATUS[status] || STATUS.unknown).color
  return (
    <div className="risk-cell">
      <div className="risk-track">
        <div className="risk-fill" style={{ width: `${Math.max(probability * 100, 2)}%`, background: color }} />
      </div>
      <span className="num" style={{ minWidth: 38, textAlign: 'right' }}>
        {formatPercent(probability)}
      </span>
    </div>
  )
}
