import { Link } from 'react-router-dom'
import { getDashboardSummary } from '../api/dashboard'
import AlertList from '../components/alerts/AlertList'
import HealthDistributionChart from '../components/charts/HealthDistributionChart'
import RiskTrendChart from '../components/charts/RiskTrendChart'
import DataTableToggle from '../components/common/DataTableToggle'
import ErrorMessage from '../components/common/ErrorMessage'
import Loader from '../components/common/Loader'
import StatCard from '../components/common/StatCard'
import MachineCard from '../components/machines/MachineCard'
import useFetch from '../hooks/useFetch'
import { FAILURE_LABELS, POLL_INTERVAL_MS, STATUS } from '../utils/constants'
import { formatDateTime, formatNumber, formatPercent } from '../utils/formatters'

export default function Dashboard() {
  const { data, error, loading, refetch } = useFetch(getDashboardSummary, [], { interval: POLL_INTERVAL_MS })

  if (loading && !data) return <Loader text="Loading fleet overview…" />
  if (error && !data) return <ErrorMessage error={error} onRetry={refetch} />

  const s = data
  const failureEntries = Object.entries(s.failure_type_counts).sort((a, b) => b[1] - a[1])

  return (
    <>
      <div className="page-header">
        <div>
          <h1>Fleet overview</h1>
          <p className="muted">Live machine health and predicted failures over the next 24 hours.</p>
        </div>
        <Link to="/predict" className="btn btn-primary">
          Run a prediction
        </Link>
      </div>

      {error && (
        <div className="mb">
          <ErrorMessage error={error} onRetry={refetch} />
        </div>
      )}

      <div className="grid stats-grid">
        <StatCard label="Machines monitored" value={s.total_machines} hint={`${s.status_counts.healthy} healthy`} />
        <StatCard
          label="Critical"
          value={s.status_counts.critical}
          icon={STATUS.critical.icon}
          iconColor={STATUS.critical.color}
          hint="Failure likely within 24h"
        />
        <StatCard
          label="Warning"
          value={s.status_counts.warning}
          icon={STATUS.warning.icon}
          iconColor={STATUS.warning.color}
          hint="Schedule maintenance"
        />
        <StatCard label="Open alerts" value={s.open_alerts} hint={`${s.critical_alerts} critical`} />
        <StatCard label="Average failure risk" value={formatPercent(s.avg_failure_probability)} hint="Latest prediction per machine" />
        <StatCard label="Readings (24h)" value={formatNumber(s.readings_last_24h, 0)} hint="Sensor data ingested" />
      </div>

      <div className="grid grid-2-1 mb">
        <DataTableToggle
          title="Fleet failure risk"
          subtitle="Hourly failure probability, last 48 hours"
          columns={[
            { key: 'timestamp', label: 'Hour', format: formatDateTime },
            { key: 'avg_probability', label: 'Fleet average', align: 'right', format: (v) => formatPercent(v, 1) },
            { key: 'max_probability', label: 'Highest machine', align: 'right', format: (v) => formatPercent(v, 1) },
          ]}
          rows={s.risk_trend}
        >
          {s.risk_trend.length ? <RiskTrendChart data={s.risk_trend} /> : <div className="empty">No predictions yet.</div>}
        </DataTableToggle>

        <div className="card">
          <div className="card-header">
            <div>
              <h2>Machine health</h2>
              <p>Current status of every machine</p>
            </div>
          </div>
          <HealthDistributionChart counts={s.status_counts} />
          {failureEntries.length > 0 && (
            <>
              <h3 style={{ margin: '22px 0 8px' }}>Predicted failure types</h3>
              <table className="table">
                <tbody>
                  {failureEntries.map(([type, n]) => (
                    <tr key={type}>
                      <td>{FAILURE_LABELS[type] || type}</td>
                      <td className="right num">
                        {n} machine{n === 1 ? '' : 's'}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </>
          )}
        </div>
      </div>

      <div className="grid grid-1-1">
        <div className="card">
          <div className="card-header">
            <div>
              <h2>Machines at risk</h2>
              <p>Highest failure probability first</p>
            </div>
            <Link to="/machines" className="small">
              All machines →
            </Link>
          </div>
          {s.at_risk_machines.length ? (
            <div className="machine-cards">
              {s.at_risk_machines.map((m) => (
                <MachineCard key={m.id} machine={m} />
              ))}
            </div>
          ) : (
            <div className="empty">No machines at risk right now.</div>
          )}
        </div>

        <div className="card">
          <div className="card-header">
            <div>
              <h2>Recent alerts</h2>
            </div>
            <Link to="/alerts" className="small">
              All alerts →
            </Link>
          </div>
          <AlertList alerts={s.recent_alerts} compact />
        </div>
      </div>
    </>
  )
}
