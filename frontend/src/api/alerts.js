import client from './client'

export const getAlerts = (params = {}) => client.get('/alerts', { params }).then((r) => r.data)
export const updateAlertStatus = (id, status) => client.patch(`/alerts/${id}`, { status }).then((r) => r.data)
