import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { getAlerts, updateAlertStatus } from '../api/alerts'
import { deleteMachine, getMachine, getMachineTypes, updateMachine } from '../api/machines'
import { getPredictionHistory, runMachinePrediction } from '../api/predictions'
import { getReadings } from '../api/sensors'
import AlertList from '../components/alerts/AlertList'
import FailureProbabilityGauge from '../components/charts/FailureProbabilityGauge'
import ProbabilityTrendChart from '../components/charts/ProbabilityTrendChart'
import SensorTrendChart from '../components/charts/SensorTrendChart'
import DataTableToggle from '../components/common/DataTableToggle'
import ErrorMessage from '../components/common/ErrorMessage'
import Loader from '../components/common/Loader'
import MachineForm from '../components/machines/MachineForm'
import ClassProbabilities from '../components/prediction/ClassProbabilities'
import { useApp } from '../context/AppContext'
import useFetch from '../hooks/useFetch'
import { FAILURE_LABELS, POLL_INTERVAL_MS, SENSORS, TIME_RANGES } from '../utils/constants'
import { formatDate, formatDateTime, formatNumber, formatPercent, formatRelative } from '../utils/formatters'

export default function MachineDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { refreshAlerts } = useApp()
  const [hours, setHours] = useState(48)
  const [editing, setEditing] = useState(false)
  const [actionError, setActionError] = useState(null)
  const [running, setRunning] = useState(false)
  const [busyAlert, setBusyAlert] = useState(null)

  const opts = { interval: POLL_INTERVAL_MS }
  const machine = useFetch(() => getMachine(id), [id], opts)
  const readings = useFetch(() => getReadings(id, { hours, limit: 1000 }), [id, hours], opts)
  const predictions = useFetch(() => getPredictionHistory(id, 1000), [id], opts)
  const alerts = useFetch(() => getAlerts({ machine_id: id, limit: 20 }), [id], opts)
  const types = useFetch(getMachineTypes, [])

  if (machine.loading && !machine.data) return <Loader />
  if (machine.error && !machine.data) {
    return (
      <>
        <ErrorMessage error={machine.error} onRetry={machine.refetch} />
        <p>
          <Link to="/machines">← Back to machines</Link>
        </p>
      </>
    )
  }

  const m = machine.data
  const allPredictions = predictions.data || []
  const latest = allPredictions[allPredictions.length - 1]
  const latestReading = readings.data?.length ? readings.data[readings.data.length - 1] : null
  const cutoff = readings.data?.length ? new Date(readings.data[0].timestamp) : null
  const visiblePredictions = cutoff ? allPredictions.filter((p) => new Date(p.timestamp) >= cutoff) : allPredictions

  const refreshAll = () => {
    machine.refetch()
    predictions.refetch()
    alerts.refetch()
    refreshAlerts()
  }

  const handleRun = async () => {
    setRunning(true)
    setActionError(null)
    try {
      await runMachinePrediction(id)
      refreshAll()
    } catch (err) {
      setActionError(err)
    } finally {
      setRunning(false)
    }
  }

  const handleDelete = async () => {
    if (!window.confirm(`Delete ${m.name} and all of its readings, predictions and alerts?`)) return
    try {
      await deleteMachine(id)
      refreshAlerts()
      navigate('/machines')
    } catch (err) {
      setActionError(err)
    }
  }

  const handleUpdate = async (data) => {
    await updateMachine(id, data)
    setEditing(false)
    machine.refetch()
  }

  const handleAlert = async (alert, status) => {
    setBusyAlert(alert.id)
    try {
      await updateAlertStatus(alert.id, status)
      alerts.refetch()
      refreshAlerts()
    } catch (err) {
      setActionError(err)
    } finally {
      setBusyAlert(null)
    }
  }

  const rangePicker = (
    <div className="segmented" aria-label="Time range">
      {TIME_RANGES.map((r) => (
        <button key={r.hours} className={hours === r.hours ? 'active' : ''} onClick={() => setHours(r.hours)}>
          {r.label}
        </button>
      ))}
    </div>
  )

  return (
    <>
      <p style={{ margin: '0 0 8px' }}>
        <Link to="/machines" className="small">
          ← All machines
        </Link>
      </p>
      <div className="page-header">
        <div>
          <h1>{m.name}</h1>
          <p className="muted">
            {m.machine_type}
            {m.location ? ` · ${m.location}` : ''} · last reading {formatRelative(m.last_reading_at)}
          </p>
        </div>
        <div className="btn-group">
          <button className="btn btn-primary" onClick={handleRun} disabled={running || !m.last_reading_at}>
            {running ? 'Running…' : 'Re-run prediction'}
          </button>
          <button className="btn" onClick={() => setEditing((v) => !v)}>
            {editing ? 'Cancel edit' : 'Edit'}
          </button>
          <button className="btn btn-danger" onClick={handleDelete}>
            Delete
          </button>
        </div>
      </div>

      {actionError && (
        <div className="mb">
          <ErrorMessage error={actionError} />
        </div>
      )}

      {editing && types.data && (
        <div className="card mb">
          <div className="card-header">
            <h2>Edit machine</h2>
          </div>
          <MachineForm types={types.data} initial={m} onSubmit={handleUpdate} onCancel={() => setEditing(false)} />
        </div>
      )}

      <div className="grid grid-1-2 mb">
        <div className="card">
          <div className="card-header">
            <h2>Current failure risk</h2>
          </div>
          {latest ? (
            <>
              <FailureProbabilityGauge probability={latest.failure_probability} riskLevel={latest.risk_level} />
              <dl className="kv" style={{ marginTop: 16 }}>
                <dt>Predicted failure</dt>
                <dd>
                  <strong>{FAILURE_LABELS[latest.predicted_failure_type]}</strong>
                </dd>
                {latestReading?.failure_type && (
                  <>
                    <dt>Recorded label (CSV)</dt>
                    <dd>
                      {FAILURE_LABELS[latestReading.failure_type] || latestReading.failure_type}
                      {latestReading.hours_to_failure != null &&
                        ` · ${formatNumber(latestReading.hours_to_failure, 0)} h to failure`}
                    </dd>
                  </>
                )}
                <dt>Predicted at</dt>
                <dd>{formatDateTime(latest.timestamp)}</dd>
                <dt>Installed</dt>
                <dd>{formatDate(m.install_date)}</dd>
              </dl>
              <div className={`recommendation ${latest.risk_level}`}>
                <strong>Recommendation: </strong>
                {latest.recommendation}
              </div>
              <h3 style={{ margin: '18px 0 10px' }}>Probability by outcome</h3>
              <ClassProbabilities probabilities={latest.class_probabilities} />
            </>
          ) : (
            <div className="empty">No predictions yet. Send sensor readings for this machine to get one.</div>
          )}
        </div>

        <DataTableToggle
          title="Failure probability over time"
          subtitle="Each point is a prediction made from one sensor reading"
          actions={rangePicker}
          columns={[
            { key: 'timestamp', label: 'Time', format: formatDateTime },
            { key: 'failure_probability', label: 'Probability', align: 'right', format: (v) => formatPercent(v, 1) },
            { key: 'predicted_failure_type', label: 'Predicted failure', format: (v) => FAILURE_LABELS[v] },
            { key: 'risk_level', label: 'Risk' },
          ]}
          rows={[...visiblePredictions].reverse()}
        >
          {visiblePredictions.length ? (
            <ProbabilityTrendChart predictions={visiblePredictions} height={330} />
          ) : (
            <div className="empty">No predictions in this range.</div>
          )}
        </DataTableToggle>
      </div>

      <div className="mb">
        <DataTableToggle
          title="Sensor readings"
          subtitle={`${readings.data?.length || 0} readings in the selected range`}
          actions={rangePicker}
          columns={[
            { key: 'timestamp', label: 'Time', format: formatDateTime },
            ...SENSORS.map((s) => ({
              key: s.key,
              label: `${s.label} (${s.unit})`,
              align: 'right',
              format: (v) => formatNumber(v, s.digits),
            })),
            { key: 'failure_type', label: 'Failure type', format: (v) => (v ? FAILURE_LABELS[v] || v : '—') },
            { key: 'hours_to_failure', label: 'Hours to failure', align: 'right', format: (v) => formatNumber(v, 0) },
          ]}
          rows={[...(readings.data || [])].reverse()}
        >
          {readings.loading && !readings.data ? (
            <Loader />
          ) : readings.data?.length ? (
            <div className="grid small-multiples">
              {SENSORS.map((s) => (
                <SensorTrendChart key={s.key} sensor={s} readings={readings.data} />
              ))}
            </div>
          ) : (
            <div className="empty">No sensor readings yet.</div>
          )}
        </DataTableToggle>
      </div>

      <div className="card">
        <div className="card-header">
          <h2>Alerts for this machine</h2>
        </div>
        <AlertList alerts={alerts.data} onUpdate={handleAlert} showMachine={false} busyId={busyAlert} />
      </div>
    </>
  )
}
