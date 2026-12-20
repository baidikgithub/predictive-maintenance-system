const toDate = (value) => (value instanceof Date ? value : new Date(value))

export const formatPercent = (value, digits = 0) =>
  value === null || value === undefined ? '—' : `${(value * 100).toFixed(digits)}%`

export const formatNumber = (value, digits = 1) =>
  value === null || value === undefined
    ? '—'
    : Number(value).toLocaleString(undefined, { minimumFractionDigits: digits, maximumFractionDigits: digits })

export const formatDateTime = (value) =>
  value ? toDate(value).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' }) : '—'

export const formatDate = (value) => (value ? toDate(value).toLocaleDateString(undefined, { dateStyle: 'medium' }) : '—')

export const formatTime = (value) =>
  value ? toDate(value).toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit' }) : '—'

/** Short axis label: "14:00" for today, otherwise "Sat 14:00". */
export const formatAxisTime = (value) => {
  const d = toDate(value)
  const time = d.toLocaleTimeString(undefined, { hour: '2-digit', minute: '2-digit' })
  if (d.toDateString() === new Date().toDateString()) return time
  return `${d.toLocaleDateString(undefined, { weekday: 'short' })} ${time}`
}

export const formatRelative = (value) => {
  if (!value) return '—'
  const seconds = Math.round((Date.now() - toDate(value).getTime()) / 1000)
  if (seconds < 60) return 'just now'
  const minutes = Math.round(seconds / 60)
  if (minutes < 60) return `${minutes} min ago`
  const hours = Math.round(minutes / 60)
  if (hours < 48) return `${hours} h ago`
  return `${Math.round(hours / 24)} days ago`
}
