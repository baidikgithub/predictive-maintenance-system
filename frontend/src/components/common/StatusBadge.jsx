import { STATUS } from '../../utils/constants'

export default function StatusBadge({ status }) {
  const meta = STATUS[status] || STATUS.unknown
  const key = STATUS[status] ? status : 'unknown'
  return (
    <span className={`status-badge status-${key}`}>
      <span className="icon" aria-hidden="true">
        {meta.icon}
      </span>
      {meta.label}
    </span>
  )
}
