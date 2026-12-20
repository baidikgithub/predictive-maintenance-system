import { Link } from 'react-router-dom'
import { FAILURE_LABELS } from '../../utils/constants'
import { formatPercent } from '../../utils/formatters'
import StatusBadge from '../common/StatusBadge'

export default function MachineCard({ machine }) {
  return (
    <Link to={`/machines/${machine.id}`} className="machine-card">
      <div className="mc-top">
        <strong>{machine.name}</strong>
        <StatusBadge status={machine.status} />
      </div>
      <div className="muted small">
        {machine.machine_type}
        {machine.location ? ` · ${machine.location}` : ''}
      </div>
      <div className="mc-prob">{formatPercent(machine.latest_failure_probability)}</div>
      <div className="small muted">
        {machine.latest_failure_type && machine.latest_failure_type !== 'none'
          ? FAILURE_LABELS[machine.latest_failure_type]
          : 'No failure expected'}
      </div>
    </Link>
  )
}
