import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { createMachine, getMachines, getMachineTypes } from '../api/machines'
import ErrorMessage from '../components/common/ErrorMessage'
import Loader from '../components/common/Loader'
import MachineForm from '../components/machines/MachineForm'
import MachineTable from '../components/machines/MachineTable'
import useFetch from '../hooks/useFetch'
import { POLL_INTERVAL_MS, STATUS } from '../utils/constants'

export default function Machines() {
  const navigate = useNavigate()
  const machines = useFetch(getMachines, [], { interval: POLL_INTERVAL_MS })
  const types = useFetch(getMachineTypes, [])
  const [query, setQuery] = useState('')
  const [status, setStatus] = useState('all')
  const [showForm, setShowForm] = useState(false)

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase()
    return (machines.data || []).filter(
      (m) =>
        (status === 'all' || m.status === status) &&
        (!q || [m.name, m.machine_type, m.location].some((v) => v?.toLowerCase().includes(q)))
    )
  }, [machines.data, query, status])

  const handleCreate = async (data) => {
    const created = await createMachine(data)
    navigate(`/machines/${created.id}`)
  }

  return (
    <>
      <div className="page-header">
        <div>
          <h1>Machines</h1>
          <p className="muted">Every monitored machine with its latest predicted failure risk.</p>
        </div>
        <button className="btn btn-primary" onClick={() => setShowForm((v) => !v)}>
          {showForm ? 'Close' : '+ Add machine'}
        </button>
      </div>

      {showForm && types.data && (
        <div className="card mb">
          <div className="card-header">
            <h2>New machine</h2>
          </div>
          <MachineForm types={types.data} onSubmit={handleCreate} onCancel={() => setShowForm(false)} submitLabel="Add machine" />
        </div>
      )}

      <div className="card">
        <div className="toolbar">
          <input
            type="search"
            placeholder="Search by name, type or location"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            aria-label="Search machines"
          />
          <div className="segmented">
            {['all', 'critical', 'warning', 'healthy', 'unknown'].map((s) => (
              <button key={s} className={status === s ? 'active' : ''} onClick={() => setStatus(s)}>
                {s === 'all' ? 'All' : STATUS[s].label}
              </button>
            ))}
          </div>
        </div>
        {machines.loading && !machines.data ? (
          <Loader />
        ) : machines.error && !machines.data ? (
          <ErrorMessage error={machines.error} onRetry={machines.refetch} />
        ) : (
          <MachineTable machines={filtered} />
        )}
      </div>
    </>
  )
}
