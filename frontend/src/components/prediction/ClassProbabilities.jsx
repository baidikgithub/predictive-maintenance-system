import { FAILURE_LABELS } from '../../utils/constants'
import { formatPercent } from '../../utils/formatters'

/** Probability of each outcome the model can predict, largest first. */
export default function ClassProbabilities({ probabilities }) {
  if (!probabilities) return null
  const rows = Object.entries(probabilities).sort((a, b) => b[1] - a[1])
  return (
    <div className="prob-bars">
      {rows.map(([cls, p]) => (
        <div className="prob-row" key={cls}>
          <span>{FAILURE_LABELS[cls] || cls}</span>
          <div className="bar" title={`${FAILURE_LABELS[cls]}: ${formatPercent(p, 1)}`}>
            <div style={{ width: `${p * 100}%` }} />
          </div>
          <span className="value">{formatPercent(p, 1)}</span>
        </div>
      ))}
    </div>
  )
}
