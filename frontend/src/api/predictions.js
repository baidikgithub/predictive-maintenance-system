import client from './client'

export const predict = (payload) => client.post('/predictions/predict', payload).then((r) => r.data)
export const runMachinePrediction = (machineId) =>
  client.post(`/predictions/machines/${machineId}/run`).then((r) => r.data)
export const getPredictionHistory = (machineId, limit = 200) =>
  client.get(`/predictions/machines/${machineId}`, { params: { limit } }).then((r) => r.data)
export const getModelInfo = () => client.get('/predictions/model').then((r) => r.data)
