import { CRITICAL_THRESHOLD, STATUS, WARNING_THRESHOLD } from '../../utils/constants'
import { formatPercent } from '../../utils/formatters'
import StatusBadge from '../common/StatusBadge'

/** Headline failure probability with a meter marking the warning and critical thresholds. */
export default function FailureProbabilityGauge({ probability, riskLevel }) {
  const color = (STATUS[riskLevel] || STATUS.unknown).color
  const pct = probability === null || probability === undefined ? null : probability * 100
  return (
    <div>
      <div style={{ display: 'flex', alignItems: 'baseline', justifyContent: 'space-between', gap: 12 }}>
        <div className="gauge-value">{formatPercent(probability)}</div>
        <StatusBadge status={riskLevel} />
      </div>
      <div className="muted small">Probability of failure within 24 hours</div>
      <div className="gauge-meter">
        <div className="gauge-track">
          <div className="gauge-fill" style={{ width: `${pct ?? 0}%`, background: color }} />
        </div>
        <div className="gauge-tick" style={{ left: `${WARNING_THRESHOLD * 100}%` }} />
        <div className="gauge-tick" style={{ left: `${CRITICAL_THRESHOLD * 100}%` }} />
      </div>
      <div className="gauge-scale">
        <span style={{ left: 0 }}>0%</span>
        <span style={{ left: `${WARNING_THRESHOLD * 100}%` }}>Warning</span>
        <span style={{ left: `${CRITICAL_THRESHOLD * 100}%` }}>Critical</span>
        <span style={{ left: '100%' }}>100%</span>
      </div>
    </div>
  )
}
