import client from './client'

export const getDashboardSummary = () => client.get('/dashboard/summary').then((r) => r.data)
export const getHealth = () => client.get('/health').then((r) => r.data)
