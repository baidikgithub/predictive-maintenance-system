import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { FAILURE_LABELS } from '../../utils/constants'
import { formatRelative } from '../../utils/formatters'
import RiskBar from '../common/RiskBar'
import StatusBadge from '../common/StatusBadge'

const COLUMNS = [
  { key: 'name', label: 'Machine' },
  { key: 'machine_type', label: 'Type' },
  { key: 'location', label: 'Location' },
  { key: 'status', label: 'Status' },
  { key: 'latest_failure_probability', label: 'Failure risk (24h)' },
  { key: 'latest_failure_type', label: 'Likely failure' },
  { key: 'last_reading_at', label: 'Last reading' },
]

const STATUS_RANK = { critical: 3, warning: 2, healthy: 1, unknown: 0 }

export default function MachineTable({ machines }) {
  const navigate = useNavigate()
  const [sort, setSort] = useState({ key: 'latest_failure_probability', dir: -1 })

  const sorted = useMemo(() => {
    const value = (m) => (sort.key === 'status' ? STATUS_RANK[m.status] : m[sort.key])
    return [...machines].sort((a, b) => {
      const va = value(a) ?? -Infinity
      const vb = value(b) ?? -Infinity
      return (va > vb ? 1 : va < vb ? -1 : 0) * sort.dir
    })
  }, [machines, sort])

  const toggle = (key) => setSort((s) => ({ key, dir: s.key === key ? -s.dir : -1 }))

  if (!machines.length) return <div className="empty">No machines match.</div>

  return (
    <div className="table-wrap">
      <table className="table">
        <thead>
          <tr>
            {COLUMNS.map((c) => (
              <th key={c.key} className="sortable" onClick={() => toggle(c.key)}>
                {c.label} {sort.key === c.key ? (sort.dir === 1 ? '▲' : '▼') : ''}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {sorted.map((m) => (
            <tr key={m.id} className="clickable" onClick={() => navigate(`/machines/${m.id}`)}>
              <td>
                <strong>{m.name}</strong>
              </td>
              <td>{m.machine_type}</td>
              <td className="muted">{m.location || '—'}</td>
              <td>
                <StatusBadge status={m.status} />
              </td>
              <td>
                <RiskBar probability={m.latest_failure_probability} status={m.status} />
              </td>
              <td>{m.latest_failure_type ? FAILURE_LABELS[m.latest_failure_type] : '—'}</td>
              <td className="muted">{formatRelative(m.last_reading_at)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
