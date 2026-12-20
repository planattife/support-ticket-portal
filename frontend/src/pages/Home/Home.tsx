import { useCallback, useEffect, useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import CreateTicketModal from '../../components/CreateTicketModal/CreateTicketModal'
import KanbanBoard from '../../components/KanbanBoard/KanbanBoard'
import KanbanCard from '../../components/KanbanCard/KanbanCard'
import ReadModal from '../../components/ReadModal/ReadModal'
import SubmitButton from '../../components/SubmitButton/SubmitButton'
import TicketDetails from '../../components/TicketDetails/TicketDetails'
import TopBar from '../../components/TopBar/TopBar'
import { clearAccessToken, getAccessToken, getApiStatus } from '../../services/api'
import { getCurrentUser, type CurrentUser } from '../../services/auth'
import { getTicketDetail, getTickets, updateTicketStatus } from '../../services/tickets'
import {
  ticketCategories,
  ticketPriorities,
  ticketStatusIds,
  ticketStatuses,
  type TicketDetail,
  type TicketListItem,
  type TicketStatus,
} from '../../types/tickets'
import './Home.css'

const toCard = (item: TicketListItem) => ({
  id: item.id,
  title: item.title,
  category: ticketCategories[item.category],
  priority: ticketPriorities[item.priority],
  date: item.created_at,
})

const Home = () => {
  const navigate = useNavigate()
  const token = getAccessToken()
  const [user, setUser] = useState<CurrentUser | null>(null)
  const [ticketsByLane, setTicketsByLane] = useState<TicketListItem[][] | null>(null)
  const [employeeTickets, setEmployeeTickets] = useState<TicketListItem[] | null>(null)
  const [createOpen, setCreateOpen] = useState(false)
  const [listError, setListError] = useState('')
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [ticket, setTicket] = useState<TicketDetail | null>(null)
  const [detailError, setDetailError] = useState('')
  const [updatingStatus, setUpdatingStatus] = useState(false)

  const logOut = useCallback(() => {
    clearAccessToken()
    navigate('/login', { replace: true })
  }, [navigate])

  useEffect(() => {
    if (!token) return
    let active = true

    const loadTickets = async () => {
      try {
        const account = await getCurrentUser()
        if (!active) return
        setUser(account)

        if (account.role === 'SUPPORT') {
          const lanes = await Promise.all(ticketStatusIds.map((status) => getTickets(status)))
          if (active) setTicketsByLane(lanes)
        } else {
          const tickets = await getTickets()
          if (active) setEmployeeTickets(tickets)
        }
      } catch (error) {
        if (!active) return
        if (getApiStatus(error) === 401) logOut()
        else setListError('Unable to load tickets.')
      }
    }

    void loadTickets()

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

  const changeStatus = async (status: TicketStatus) => {
    if (user?.role !== 'SUPPORT' || !ticket || updatingStatus) return

    setUpdatingStatus(true)
    setDetailError('')
    try {
      const result = await updateTicketStatus(ticket.id, status)
      const updated = { ...ticket, ...result }
      setTicket(updated)
      setTicketsByLane((current) => current?.map((lane, index) => {
        const remaining = lane.filter((item) => item.id !== updated.id)
        if (ticketStatusIds[index] !== updated.status) return remaining

        return [...remaining, updated].sort(
          (first, second) => second.created_at.localeCompare(first.created_at) || second.id - first.id,
        )
      }) ?? null)

      try {
        setTicket(await getTicketDetail(updated.id))
      } catch (error) {
        if (getApiStatus(error) === 401) logOut()
        else setDetailError('Status saved. Reopen the ticket to reload its history.')
      }
    } catch (error) {
      const status = getApiStatus(error)
      if (status === 401) logOut()
      else if (status === 409) setDetailError('This status change is no longer allowed. Reopen the ticket to reload its status.')
      else if (status === 404) setDetailError('Ticket not found.')
      else setDetailError('Unable to update the ticket status.')
    } finally {
      setUpdatingStatus(false)
    }
  }

  const lanes = ticketStatusIds.map((status, index) => ({
    name: ticketStatuses[status],
    cards: (ticketsByLane?.[index] ?? []).map(toCard),
  }))
  const loading = !ticketsByLane && !employeeTickets && !listError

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
      {loading && (
        <p className="board-message" role="status">Loading tickets…</p>
      )}
      {user?.role === 'SUPPORT' && (
        <KanbanBoard
          lanes={lanes}
          className="home-board"
          aria-label="Support tickets"
          onTicketSelect={openTicket}
        />
      )}
      {user?.role === 'EMPLOYEE' && (
        <>
          <div className="employee-actions">
            <SubmitButton
              type="button"
              size="small"
              label="Create a Ticket"
              onClick={() => setCreateOpen(true)}
            />
          </div>
          <div className="employee-tickets">
            <h1>My Tickets</h1>
            {employeeTickets?.length === 0 && <p>No tickets yet.</p>}
            {employeeTickets?.map((item) => {
              const { id, ...card } = toCard(item)
              return (
                <KanbanCard
                  key={id}
                  {...card}
                  status={ticketStatuses[item.status]}
                  onClick={() => openTicket(id)}
                />
              )
            })}
          </div>
          <CreateTicketModal
            open={createOpen}
            onClose={() => setCreateOpen(false)}
            onCreated={() => setCreateOpen(false)}
            onUnauthorized={logOut}
          />
        </>
      )}
      <ReadModal
        title="Ticket details"
        open={selectedId !== null}
        onClose={() => {
          if (!updatingStatus) setSelectedId(null)
        }}
      >
        {detailError && <p role="alert">{detailError}</p>}
        {updatingStatus && <p role="status">Updating status…</p>}
        {selectedId !== null && !ticket && !detailError && <p role="status">Loading ticket…</p>}
        {ticket && (
          <TicketDetails
            ticket={ticket}
            updatingStatus={updatingStatus}
            onStatusChange={user?.role === 'SUPPORT' ? changeStatus : undefined}
          />
        )}
      </ReadModal>
    </main>
  )
}

export default Home
