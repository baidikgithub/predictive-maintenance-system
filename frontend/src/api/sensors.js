import client from './client'

export const getReadings = (machineId, { limit = 200, hours } = {}) =>
  client.get(`/sensors/readings/${machineId}`, { params: { limit, hours } }).then((r) => r.data)

export const postReading = (reading) => client.post('/sensors/readings', reading).then((r) => r.data)
