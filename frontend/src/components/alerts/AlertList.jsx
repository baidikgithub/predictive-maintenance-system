import { Link } from 'react-router-dom'
import { ALERT_STATUS, FAILURE_LABELS } from '../../utils/constants'
import { formatDateTime, formatPercent, formatRelative } from '../../utils/formatters'
import StatusBadge from '../common/StatusBadge'

/**
 * List of alerts. Pass `onUpdate(alert, status)` to show acknowledge/resolve buttons.
 * `compact` hides the long message (used on the dashboard).
 */
export default function AlertList({ alerts, onUpdate, compact = false, showMachine = true, busyId }) {
  if (!alerts?.length) return <div className="empty">No alerts. All machines are within normal limits.</div>

  return (
    <div className="alert-list">
      {alerts.map((a) => (
        <div key={a.id} className={`alert-item ${a.status}`}>
          <StatusBadge status={a.severity} />
          <div className="alert-body">
            <div className="alert-title">
              {showMachine && <Link to={`/machines/${a.machine_id}`}>{a.machine_name}</Link>}
              <span>
                {FAILURE_LABELS[a.failure_type] || a.failure_type} · {formatPercent(a.failure_probability)}
              </span>
              <span className="tag">{ALERT_STATUS[a.status]}</span>
            </div>
            {!compact && <div className="alert-msg">{a.message}</div>}
            <div className="alert-meta" title={formatDateTime(a.created_at)}>
              Raised {formatRelative(a.created_at)}
              {a.resolved_at && ` · resolved ${formatRelative(a.resolved_at)}`}
            </div>
          </div>
          {onUpdate && a.status !== 'resolved' && (
            <div className="alert-actions">
              {a.status === 'open' && (
                <button className="btn btn-sm" disabled={busyId === a.id} onClick={() => onUpdate(a, 'acknowledged')}>
                  Acknowledge
                </button>
              )}
              <button className="btn btn-sm" disabled={busyId === a.id} onClick={() => onUpdate(a, 'resolved')}>
                Resolve
              </button>
            </div>
          )}
        </div>
      ))}
    </div>
  )
}
