import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { getAlerts } from '../api/alerts'
import usePolling from '../hooks/usePolling'
import { POLL_INTERVAL_MS } from '../utils/constants'

const AppContext = createContext(null)

/** Global state shared by the shell: open alert count and API connectivity. */
export function AppProvider({ children }) {
  const [openAlertCount, setOpenAlertCount] = useState(0)
  const [apiOnline, setApiOnline] = useState(true)
  const [lastUpdated, setLastUpdated] = useState(null)

  const refreshAlerts = useCallback(async () => {
    try {
      const alerts = await getAlerts({ status: 'open', limit: 1000 })
      setOpenAlertCount(alerts.length)
      setApiOnline(true)
      setLastUpdated(new Date())
    } catch {
      setApiOnline(false)
    }
  }, [])

  useEffect(() => {
    refreshAlerts()
  }, [refreshAlerts])
  usePolling(refreshAlerts, POLL_INTERVAL_MS)

  return (
    <AppContext.Provider value={{ openAlertCount, apiOnline, lastUpdated, refreshAlerts }}>
      {children}
    </AppContext.Provider>
  )
}

export function useApp() {
  const ctx = useContext(AppContext)
  if (!ctx) throw new Error('useApp must be used inside <AppProvider>')
  return ctx
}
