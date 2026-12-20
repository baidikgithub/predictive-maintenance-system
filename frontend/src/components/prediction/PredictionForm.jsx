import { useEffect, useState } from 'react'
import { getReadings } from '../../api/sensors'
import { SENSORS } from '../../utils/constants'
import { formatNumber } from '../../utils/formatters'
import ErrorMessage from '../common/ErrorMessage'

// Example scenarios, as multipliers on a machine type's nominal values.
const PRESETS = {
  Normal: {},
  Overheating: { temperature: 1.42, vibration: 1.2, rotational_speed: 0.97 },
  'Bearing wear': { vibration: 3.0, temperature: 1.1, rotational_speed: 0.98 },
  'Pressure leak': { pressure: 0.62, vibration: 1.28, temperature: 1.05 },
  'Electrical fault': { voltage: 0.89, rotational_speed: 0.93, temperature: 1.07 },
}

const round = (value, sensor) => Number(value.toFixed(sensor.digits))

function applyPreset(nominal, preset) {
  return Object.fromEntries(SENSORS.map((s) => [s.key, round(nominal[s.key] * (preset[s.key] ?? 1), s)]))
}

/**
 * Sensor-value form. Either pick a machine (its recent history is used for
 * trend features) or just a machine type.
 */
export default function PredictionForm({ machines, types, onSubmit, submitting }) {
  const [mode, setMode] = useState('type')
  const [machineId, setMachineId] = useState('')
  const [machineType, setMachineType] = useState(types[0]?.name || '')
  const [values, setValues] = useState(() => (types[0] ? applyPreset(types[0].nominal, {}) : {}))
  const [error, setError] = useState(null)

  const activeType = mode === 'machine' ? machines.find((m) => String(m.id) === machineId)?.machine_type : machineType
  const nominal = types.find((t) => t.name === activeType)?.nominal

  useEffect(() => {
    if (mode === 'machine' && !machineId && machines[0]) setMachineId(String(machines[0].id))
  }, [mode, machineId, machines])

  useEffect(() => {
    if (nominal) setValues(applyPreset(nominal, {}))
  }, [activeType]) // eslint-disable-line react-hooks/exhaustive-deps

  const loadLatest = async () => {
    setError(null)
    try {
      const [latest] = (await getReadings(machineId, { limit: 1 })).slice(-1)
      if (!latest) throw new Error('This machine has no readings yet.')
      setValues(Object.fromEntries(SENSORS.map((s) => [s.key, round(latest[s.key], s)])))
    } catch (err) {
      setError(err)
    }
  }

  const submit = (e) => {
    e.preventDefault()
    const payload = Object.fromEntries(SENSORS.map((s) => [s.key, Number(values[s.key])]))
    if (mode === 'machine') payload.machine_id = Number(machineId)
    else payload.machine_type = machineType
    onSubmit(payload)
  }

  return (
    <form onSubmit={submit}>
      <div className="toolbar">
        <div className="segmented">
          <button type="button" className={mode === 'type' ? 'active' : ''} onClick={() => setMode('type')}>
            By machine type
          </button>
          <button
            type="button"
            className={mode === 'machine' ? 'active' : ''}
            onClick={() => setMode('machine')}
            disabled={!machines.length}
          >
            For an existing machine
          </button>
        </div>
      </div>

      <div className="form-grid" style={{ marginBottom: 14 }}>
        {mode === 'type' ? (
          <div className="field">
            <label htmlFor="pf-type">Machine type</label>
            <select id="pf-type" value={machineType} onChange={(e) => setMachineType(e.target.value)}>
              {types.map((t) => (
                <option key={t.name}>{t.name}</option>
              ))}
            </select>
          </div>
        ) : (
          <div className="field">
            <label htmlFor="pf-machine">Machine</label>
            <select id="pf-machine" value={machineId} onChange={(e) => setMachineId(e.target.value)}>
              {machines.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name} ({m.machine_type})
                </option>
              ))}
            </select>
            <span className="hint">Its previous readings are used to compute trend features.</span>
          </div>
        )}
      </div>

      <div className="toolbar">
        <span className="muted small">Fill with:</span>
        {Object.entries(PRESETS).map(([name, preset]) => (
          <button key={name} type="button" className="btn btn-sm" onClick={() => nominal && setValues(applyPreset(nominal, preset))}>
            {name}
          </button>
        ))}
        {mode === 'machine' && (
          <button type="button" className="btn btn-sm" onClick={loadLatest}>
            Latest reading
          </button>
        )}
      </div>

      <div className="form-grid">
        {SENSORS.map((s) => (
          <div className="field" key={s.key}>
            <label htmlFor={`pf-${s.key}`}>
              {s.label} ({s.unit})
            </label>
            <input
              id={`pf-${s.key}`}
              type="number"
              step={s.step}
              required
              value={values[s.key] ?? ''}
              onChange={(e) => setValues((v) => ({ ...v, [s.key]: e.target.value }))}
            />
            {nominal && (
              <span className="hint">
                Nominal {formatNumber(nominal[s.key], s.digits)} {s.unit}
              </span>
            )}
          </div>
        ))}
      </div>

      {error && (
        <div style={{ marginTop: 12 }}>
          <ErrorMessage error={error} />
        </div>
      )}
      <div className="form-actions">
        <button className="btn btn-primary" type="submit" disabled={submitting}>
          {submitting ? 'Predicting…' : 'Predict'}
        </button>
      </div>
    </form>
  )
}
