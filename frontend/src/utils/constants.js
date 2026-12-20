export const POLL_INTERVAL_MS = 10000

// Must match WARNING_THRESHOLD / CRITICAL_THRESHOLD in backend settings.
export const WARNING_THRESHOLD = 0.4
export const CRITICAL_THRESHOLD = 0.7

// Status is always shown with an icon and a label, never colour alone.
export const STATUS = {
  healthy: { label: 'Healthy', icon: '✓', color: 'var(--status-good)' },
  warning: { label: 'Warning', icon: '!', color: 'var(--status-warning)' },
  critical: { label: 'Critical', icon: '✕', color: 'var(--status-critical)' },
  unknown: { label: 'No data', icon: '?', color: 'var(--status-unknown)' },
}

export const ALERT_STATUS = {
  open: 'Open',
  acknowledged: 'Acknowledged',
  resolved: 'Resolved',
}

export const FAILURE_LABELS = {
  none: 'No failure',
  overheating: 'Overheating',
  bearing_failure: 'Bearing failure',
  pressure_failure: 'Pressure failure',
  electrical_failure: 'Electrical failure',
}

export const SENSORS = [
  { key: 'temperature', label: 'Temperature', unit: '°C', step: 0.1, digits: 1 },
  { key: 'vibration', label: 'Vibration', unit: 'mm/s', step: 0.01, digits: 2 },
  { key: 'pressure', label: 'Pressure', unit: 'bar', step: 0.01, digits: 2 },
  { key: 'voltage', label: 'Voltage', unit: 'V', step: 0.1, digits: 1 },
  { key: 'rotational_speed', label: 'Rotational speed', unit: 'rpm', step: 1, digits: 0 },
]

export const TIME_RANGES = [
  { label: '24h', hours: 24 },
  { label: '48h', hours: 48 },
  { label: '7d', hours: 168 },
]
