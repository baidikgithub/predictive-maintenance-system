import { useEffect, useState } from 'react'

const VARS = {
  series1: '--series-1',
  series2: '--series-2',
  grid: '--grid',
  axis: '--text-muted',
  text: '--text-secondary',
  surface: '--surface-1',
  good: '--status-good',
  warning: '--status-warning',
  critical: '--status-critical',
}

function read() {
  const style = getComputedStyle(document.documentElement)
  return Object.fromEntries(Object.entries(VARS).map(([k, v]) => [k, style.getPropertyValue(v).trim()]))
}

/** Resolved chart colours from the CSS tokens; updates when the OS switches light/dark. */
export default function useChartColors() {
  const [colors, setColors] = useState(read)
  useEffect(() => {
    const mq = window.matchMedia('(prefers-color-scheme: dark)')
    const update = () => setColors(read())
    mq.addEventListener('change', update)
    return () => mq.removeEventListener('change', update)
  }, [])
  return colors
}
