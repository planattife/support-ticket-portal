import { api, setAccessToken } from './api'

export type CurrentUser = {
  username: string
  role: 'EMPLOYEE' | 'SUPPORT'
}

export const login = async (username: string, password: string) => {
  const { data } = await api.post<{ access_token: string }>('/api/auth/login', { username, password })
  setAccessToken(data.access_token)
}

export const getCurrentUser = async () => {
  const { data } = await api.get<CurrentUser>('/api/auth/me')
  return data
}
