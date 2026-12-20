import { useCallback, useEffect, useRef, useState } from 'react'
import usePolling from './usePolling'

/**
 * Fetch data with loading/error state.
 * - `deps` re-run the fetch when they change.
 * - `interval` (ms) refreshes silently in the background.
 */
export default function useFetch(fetcher, deps = [], { interval = 0 } = {}) {
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(true)
  const requestId = useRef(0)

  // eslint-disable-next-line react-hooks/exhaustive-deps
  const run = useCallback(fetcher, deps)

  const load = useCallback(
    async (silent = false) => {
      const id = ++requestId.current
      if (!silent) setLoading(true)
      try {
        const result = await run()
        if (id === requestId.current) {
          setData(result)
          setError(null)
        }
      } catch (err) {
        if (id === requestId.current) setError(err)
      } finally {
        if (id === requestId.current) setLoading(false)
      }
    },
    [run]
  )

  useEffect(() => {
    load()
  }, [load])

  usePolling(() => load(true), interval, interval > 0)

  return { data, error, loading, refetch: () => load(true), setData }
}
