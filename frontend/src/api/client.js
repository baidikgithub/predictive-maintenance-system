import axios from 'axios'

const client = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api/v1',
  timeout: 15000,
})

// Turn FastAPI error bodies into readable Error messages.
client.interceptors.response.use(
  (response) => response,
  (error) => {
    const detail = error.response?.data?.detail
    let message = error.message
    if (typeof detail === 'string') message = detail
    else if (Array.isArray(detail)) message = detail.map((d) => `${d.loc?.slice(1).join('.')}: ${d.msg}`).join('; ')
    else if (!error.response) message = 'Cannot reach the API server. Is the backend running on port 8000?'
    const err = new Error(message)
    err.status = error.response?.status
    return Promise.reject(err)
  }
)

export default client
