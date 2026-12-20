import { FAILURE_LABELS } from '../../utils/constants'
import FailureProbabilityGauge from '../charts/FailureProbabilityGauge'
import ClassProbabilities from './ClassProbabilities'

export default function PredictionResult({ result }) {
  if (!result) {
    return (
      <div className="empty">
        Enter sensor values and click <strong>Predict</strong> to see the failure risk.
      </div>
    )
  }
  return (
    <div>
      <FailureProbabilityGauge probability={result.failure_probability} riskLevel={result.risk_level} />
      <dl className="kv" style={{ marginTop: 18 }}>
        <dt>Predicted failure</dt>
        <dd>
          <strong>{FAILURE_LABELS[result.predicted_failure_type]}</strong>
        </dd>
        <dt>Model version</dt>
        <dd className="muted">{result.model_version}</dd>
      </dl>
      <div className={`recommendation ${result.risk_level}`}>
        <strong>Recommendation: </strong>
        {result.recommendation}
      </div>
      <h3 style={{ margin: '20px 0 10px' }}>Probability by outcome</h3>
      <ClassProbabilities probabilities={result.class_probabilities} />
    </div>
  )
}
