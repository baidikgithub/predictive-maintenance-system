import { useState } from 'react'
import { getMachines, getMachineTypes } from '../api/machines'
import { getModelInfo, predict } from '../api/predictions'
import ErrorMessage from '../components/common/ErrorMessage'
import Loader from '../components/common/Loader'
import PredictionForm from '../components/prediction/PredictionForm'
import PredictionResult from '../components/prediction/PredictionResult'
import useFetch from '../hooks/useFetch'

export default function Predict() {
  const types = useFetch(getMachineTypes, [])
  const machines = useFetch(getMachines, [])
  const model = useFetch(getModelInfo, [])
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [submitting, setSubmitting] = useState(false)

  const handleSubmit = async (payload) => {
    setSubmitting(true)
    setError(null)
    try {
      setResult(await predict(payload))
    } catch (err) {
      setError(err)
      setResult(null)
    } finally {
      setSubmitting(false)
    }
  }

  if (types.loading || machines.loading) return <Loader />
  if (types.error) return <ErrorMessage error={types.error} onRetry={types.refetch} />

  const m = model.data
  return (
    <>
      <div className="page-header">
        <div>
          <h1>Failure prediction</h1>
          <p className="muted">
            Enter sensor values to estimate the probability of failure in the next 24 hours. Nothing is saved.
          </p>
        </div>
      </div>

      {m && !m.loaded && (
        <div className="mb">
          <ErrorMessage error={{ message: 'No trained model is loaded. Run `python -m ml.train` in the backend folder, then restart the API.' }} />
        </div>
      )}

      <div className="grid grid-1-1">
        <div className="card">
          <div className="card-header">
            <h2>Sensor values</h2>
          </div>
          <PredictionForm
            types={types.data || []}
            machines={machines.data || []}
            onSubmit={handleSubmit}
            submitting={submitting}
          />
        </div>
        <div className="card">
          <div className="card-header">
            <h2>Result</h2>
          </div>
          {error ? <ErrorMessage error={error} /> : <PredictionResult result={result} />}
        </div>
      </div>
    </>
  )
}
