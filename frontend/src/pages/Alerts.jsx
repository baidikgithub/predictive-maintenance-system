import { useState } from 'react'
import { getAlerts, updateAlertStatus } from '../api/alerts'
import AlertList from '../components/alerts/AlertList'
import ErrorMessage from '../components/common/ErrorMessage'
import Loader from '../components/common/Loader'
import { useApp } from '../context/AppContext'
import useFetch from '../hooks/useFetch'
import { ALERT_STATUS, POLL_INTERVAL_MS } from '../utils/constants'

const FILTERS = [['open', ALERT_STATUS.open], ['acknowledged', ALERT_STATUS.acknowledged], ['resolved', ALERT_STATUS.resolved], ['all', 'All']]

export default function Alerts() {
  const { refreshAlerts } = useApp()
  const [filter, setFilter] = useState('open')
  const [busyId, setBusyId] = useState(null)
  const [actionError, setActionError] = useState(null)
  const alerts = useFetch(
    () => getAlerts({ status: filter === 'all' ? undefined : filter, limit: 500 }),
    [filter],
    { interval: POLL_INTERVAL_MS }
  )

  const handleUpdate = async (alert, status) => {
    setBusyId(alert.id)
    setActionError(null)
    try {
      await updateAlertStatus(alert.id, status)
      alerts.refetch()
      refreshAlerts()
    } catch (err) {
      setActionError(err)
    } finally {
      setBusyId(null)
    }
  }

  return (
    <>
      <div className="page-header">
        <div>
          <h1>Alerts</h1>
          <p className="muted">Raised automatically when a machine's predicted failure risk crosses a threshold.</p>
        </div>
      </div>
      <div className="card">
        <div className="toolbar">
          <div className="segmented">
            {FILTERS.map(([key, label]) => (
              <button key={key} className={filter === key ? 'active' : ''} onClick={() => setFilter(key)}>
                {label}
              </button>
            ))}
          </div>
        </div>
        {actionError && <ErrorMessage error={actionError} />}
        {alerts.loading && !alerts.data ? (
          <Loader />
        ) : alerts.error && !alerts.data ? (
          <ErrorMessage error={alerts.error} onRetry={alerts.refetch} />
        ) : (
          <AlertList alerts={alerts.data} onUpdate={handleUpdate} busyId={busyId} />
        )}
      </div>
    </>
  )
}
