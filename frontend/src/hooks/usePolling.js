import { useEffect, useRef } from 'react'

/** Call `callback` every `intervalMs` while `enabled`. Pauses while the tab is hidden. */
export default function usePolling(callback, intervalMs, enabled = true) {
  const saved = useRef(callback)
  useEffect(() => {
    saved.current = callback
  }, [callback])

  useEffect(() => {
    if (!enabled || !intervalMs) return undefined
    const id = setInterval(() => {
      if (document.visibilityState === 'visible') saved.current()
    }, intervalMs)
    return () => clearInterval(id)
  }, [intervalMs, enabled])
}
