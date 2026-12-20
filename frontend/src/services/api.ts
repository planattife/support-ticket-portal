import axios from 'axios'

const accessTokenKey = 'support-portal-access-token'

export const getAccessToken = () => sessionStorage.getItem(accessTokenKey)

export const setAccessToken = (token: string) => {
  sessionStorage.setItem(accessTokenKey, token)
}

export const clearAccessToken = () => {
  sessionStorage.removeItem(accessTokenKey)
}

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  timeout: 10000,
})

api.interceptors.request.use((config) => {
  const token = getAccessToken()
  if (token) config.headers.set('Authorization', 'Bearer ' + token)
  return config
})

export const getApiStatus = (error: unknown) => (
  axios.isAxiosError(error) ? error.response?.status : undefined
)
