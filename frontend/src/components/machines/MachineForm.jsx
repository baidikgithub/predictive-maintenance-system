import { useState } from 'react'
import ErrorMessage from '../common/ErrorMessage'

const EMPTY = { name: '', machine_type: '', location: '', install_date: '' }

/** Create (or edit, when `initial` is given) a machine. */
export default function MachineForm({ types, initial, onSubmit, onCancel, submitLabel = 'Save machine' }) {
  const [form, setForm] = useState({ ...EMPTY, ...initial, machine_type: initial?.machine_type || types[0]?.name || '' })
  const [error, setError] = useState(null)
  const [saving, setSaving] = useState(false)

  const set = (field) => (e) => setForm((f) => ({ ...f, [field]: e.target.value }))

  const submit = async (e) => {
    e.preventDefault()
    setSaving(true)
    setError(null)
    try {
      await onSubmit({
        name: form.name.trim(),
        machine_type: form.machine_type,
        location: form.location?.trim() || null,
        install_date: form.install_date || null,
      })
    } catch (err) {
      setError(err)
    } finally {
      setSaving(false)
    }
  }

  return (
    <form onSubmit={submit}>
      <div className="form-grid">
        <div className="field">
          <label htmlFor="mf-name">Name</label>
          <input id="mf-name" required value={form.name} onChange={set('name')} placeholder="e.g. CNC-03" />
        </div>
        <div className="field">
          <label htmlFor="mf-type">Type</label>
          <select id="mf-type" value={form.machine_type} onChange={set('machine_type')}>
            {types.map((t) => (
              <option key={t.name} value={t.name}>
                {t.name}
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label htmlFor="mf-location">Location</label>
          <input id="mf-location" value={form.location || ''} onChange={set('location')} placeholder="e.g. Hall A" />
        </div>
        <div className="field">
          <label htmlFor="mf-date">Install date</label>
          <input id="mf-date" type="date" value={form.install_date || ''} onChange={set('install_date')} />
        </div>
      </div>
      {error && (
        <div style={{ marginTop: 12 }}>
          <ErrorMessage error={error} />
        </div>
      )}
      <div className="form-actions">
        <button className="btn btn-primary" type="submit" disabled={saving}>
          {saving ? 'Saving…' : submitLabel}
        </button>
        {onCancel && (
          <button className="btn" type="button" onClick={onCancel}>
            Cancel
          </button>
        )}
      </div>
    </form>
  )
}
