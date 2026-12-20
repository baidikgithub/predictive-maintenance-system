import { useState } from 'react'
import { getMachines, getMachineTypes } from '../api/machines'
import { getModelInfo, predict } from '../api/predictions'
import ErrorMessage from '../components/common/ErrorMessage'
import Loader from '../components/common/Loader'
import PredictionForm from '../components/prediction/PredictionForm'
import PredictionResult from '../components/prediction/PredictionResult'
import useFetch from '../hooks/useFetch'
import { formatDateTime, formatPercent } from '../utils/formatters'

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

      <div className="grid grid-1-1 mb">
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

      {m?.loaded && (
        <div className="card">
          <div className="card-header">
            <div>
              <h2>About the model</h2>
              <p>Scores measured on machines held out from training</p>
            </div>
          </div>
          <dl className="kv">
            <dt>Algorithm</dt>
            <dd>{m.model_name.replace(/_/g, ' ')}</dd>
            <dt>Trained</dt>
            <dd>{formatDateTime(m.trained_at)}</dd>
            <dt>Failure detection ROC-AUC</dt>
            <dd className="num">{m.metrics?.binary_failure?.roc_auc ?? '—'}</dd>
            <dt>Recall (failures caught)</dt>
            <dd className="num">{formatPercent(m.metrics?.binary_failure?.recall, 1)}</dd>
            <dt>Precision (alerts that were real)</dt>
            <dd className="num">{formatPercent(m.metrics?.binary_failure?.precision, 1)}</dd>
            <dt>Macro F1 (failure type)</dt>
            <dd className="num">{m.metrics?.macro_f1 ?? '—'}</dd>
            <dt>Features</dt>
            <dd>{m.feature_columns?.length} (sensor values, rolling mean/std, rate of change, machine type)</dd>
          </dl>
        </div>
      )}
    </>
  )
}
