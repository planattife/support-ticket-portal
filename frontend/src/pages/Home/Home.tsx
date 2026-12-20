import { useCallback, useEffect, useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import KanbanBoard from '../../components/KanbanBoard/KanbanBoard'
import ReadModal from '../../components/ReadModal/ReadModal'
import TicketDetails from '../../components/TicketDetails/TicketDetails'
import TopBar from '../../components/TopBar/TopBar'
import { clearAccessToken, getAccessToken, getApiStatus } from '../../services/api'
import { getCurrentUser, type CurrentUser } from '../../services/auth'
import { getTicketDetail, getTicketsByStatus } from '../../services/tickets'
import {
  ticketCategories,
  ticketPriorities,
  ticketStatusIds,
  ticketStatuses,
  type TicketDetail,
  type TicketListItem,
} from '../../types/tickets'
import './Home.css'

const Home = () => {
  const navigate = useNavigate()
  const token = getAccessToken()
  const [user, setUser] = useState<CurrentUser | null>(null)
  const [ticketsByLane, setTicketsByLane] = useState<TicketListItem[][] | null>(null)
  const [listError, setListError] = useState('')
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [ticket, setTicket] = useState<TicketDetail | null>(null)
  const [detailError, setDetailError] = useState('')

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
        else setListError('Unable to load your account.')
      })

    Promise.all(ticketStatusIds.map((status) => getTicketsByStatus(status)))
      .then((lanes) => {
        if (active) setTicketsByLane(lanes)
      })
      .catch((error: unknown) => {
        if (!active) return
        if (getApiStatus(error) === 401) logOut()
        else setListError('Unable to load tickets.')
      })

    return () => {
      active = false
    }
  }, [token, logOut])

  useEffect(() => {
    if (selectedId === null || !token) return
    let active = true

    getTicketDetail(selectedId)
      .then((result) => {
        if (active) setTicket(result)
      })
      .catch((error: unknown) => {
        if (!active) return
        const status = getApiStatus(error)
        if (status === 401) logOut()
        else setDetailError(status === 404 ? 'Ticket not found.' : 'Unable to load ticket details.')
      })

    return () => {
      active = false
    }
  }, [selectedId, token, logOut])

  if (!token) return <Navigate to="/login" replace />

  const openTicket = (id: number) => {
    setDetailError('')
    setTicket(null)
    setSelectedId(id)
  }

  const lanes = ticketStatusIds.map((status, index) => ({
    name: ticketStatuses[status],
    cards: (ticketsByLane?.[index] ?? []).map((item) => ({
      id: item.id,
      title: item.title,
      category: ticketCategories[item.category],
      priority: ticketPriorities[item.priority],
      date: item.created_at,
    })),
  }))

  return (
    <main className="home-page">
      {user && (
        <TopBar
          title="Support Tickets Portal"
          userName={user.username}
          role={user.role === 'SUPPORT' ? 'Support' : 'Employee'}
          onLogout={logOut}
        />
      )}
      {listError && <p className="board-message" role="alert">{listError}</p>}
      {!ticketsByLane && !listError && (
        <p className="board-message" role="status">Loading tickets…</p>
      )}
      <KanbanBoard
        lanes={lanes}
        className="home-board"
        aria-label="Support tickets"
        onTicketSelect={openTicket}
      />
      <ReadModal title="Ticket details" open={selectedId !== null} onClose={() => setSelectedId(null)}>
        {detailError && <p role="alert">{detailError}</p>}
        {selectedId !== null && !ticket && !detailError && <p role="status">Loading ticket…</p>}
        {ticket && <TicketDetails ticket={ticket} />}
      </ReadModal>
    </main>
  )
}

export default Home
