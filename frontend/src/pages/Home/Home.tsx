import { useCallback, useEffect, useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import TicketFilterBar from '../../components/TicketFilterBar/TicketFilterBar'
import TopBar from '../../components/TopBar/TopBar'
import { clearAccessToken, getAccessToken, getApiStatus } from '../../services/api'
import { getCurrentUser, type CurrentUser } from '../../services/auth'
import type { TicketFilters } from '../../types/tickets'
import HomeEmployee, { EmployeeCreateTicket } from './HomeEmployee'
import HomeSupport from './HomeSupport'
import './Home.css'

const Home = () => {
  const navigate = useNavigate()
  const token = getAccessToken()
  const [user, setUser] = useState<CurrentUser | null>(null)
  const [error, setError] = useState('')
  const [filter, setFilter] = useState<{ values: TicketFilters; version: number }>({
    values: {},
    version: 0,
  })

  const logOut = useCallback(() => {
    clearAccessToken()
    navigate('/login', { replace: true })
  }, [navigate])

  useEffect(() => {
    if (!token) return
    let active = true

    getCurrentUser()
      .then((account) => {
        if (active) setUser(account)
      })
      .catch((error: unknown) => {
        if (!active) return
        if (getApiStatus(error) === 401) logOut()
        else setError('Unable to load your account.')
      })

    return () => {
      active = false
    }
  }, [token, logOut])

  if (!token) return <Navigate to="/login" replace />

  return (
    <main className="home-page">
      {error && <p className="board-message" role="alert">{error}</p>}
      {!user && !error && <p className="board-message" role="status">Loading tickets…</p>}
      {user && (
        <TopBar
          title="Support Tickets Portal"
          userName={user.username}
          role={user.role === 'SUPPORT' ? 'Support' : 'Employee'}
          onLogout={logOut}
        />
      )}
      {user?.role === 'EMPLOYEE' && <EmployeeCreateTicket onUnauthorized={logOut} />}
      {user && (
        <TicketFilterBar
          onApply={(values) => setFilter((current) => ({ values, version: current.version + 1 }))}
        />
      )}
      {user?.role === 'EMPLOYEE' && (
        <HomeEmployee key={filter.version} filters={filter.values} onUnauthorized={logOut} />
      )}
      {user?.role === 'SUPPORT' && (
        <HomeSupport key={filter.version} filters={filter.values} onUnauthorized={logOut} />
      )}
    </main>
  )
}

export default Home
