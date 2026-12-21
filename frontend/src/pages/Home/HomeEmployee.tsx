import { useEffect, useState } from 'react'
import CreateTicketModal from '../../components/CreateTicketModal/CreateTicketModal'
import KanbanCard from '../../components/KanbanCard/KanbanCard'
import SubmitButton from '../../components/SubmitButton/SubmitButton'
import TicketDetailsModal from '../../components/TicketDetailsModal/TicketDetailsModal'
import { getApiStatus } from '../../services/api'
import { getTicketPage } from '../../services/tickets'
import { ticketStatuses, type TicketFilters, type TicketPage } from '../../types/tickets'
import { toCard } from './ticketCard'

const PAGE_SIZE = 5

type HomeEmployeeProps = {
  filters: TicketFilters
  onUnauthorized: () => void
}

export const EmployeeCreateTicket = ({ onUnauthorized }: { onUnauthorized: () => void }) => {
  const [open, setOpen] = useState(false)
  const close = () => setOpen(false)

  return (
    <>
      <div className="employee-actions">
        <SubmitButton type="button" size="small" label="Create a Ticket" onClick={() => setOpen(true)} />
      </div>
      <CreateTicketModal open={open} onClose={close} onCreated={close} onUnauthorized={onUnauthorized} />
    </>
  )
}

const HomeEmployee = ({ filters, onUnauthorized }: HomeEmployeeProps) => {
  const [tickets, setTickets] = useState<TicketPage | null>(null)
  const [loadingMore, setLoadingMore] = useState(false)
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true

    getTicketPage(1, filters, PAGE_SIZE)
      .then((page) => {
        if (active) setTickets(page)
      })
      .catch((error: unknown) => {
        if (!active) return
        if (getApiStatus(error) === 401) onUnauthorized()
        else setError('Unable to load tickets.')
      })

    return () => {
      active = false
    }
  }, [filters, onUnauthorized])

  const hasMore = tickets && tickets.page * tickets.page_size < tickets.total

  const loadMore = async () => {
    if (!tickets || !hasMore || loadingMore) return

    setLoadingMore(true)
    setError('')
    try {
      const next = await getTicketPage(tickets.page + 1, filters, PAGE_SIZE)
      const loadedIds = new Set(tickets.items.map((item) => item.id))
      setTickets({
        ...next,
        items: [...tickets.items, ...next.items.filter((item) => !loadedIds.has(item.id))],
      })
    } catch (error) {
      if (getApiStatus(error) === 401) onUnauthorized()
      else setError('Unable to load more tickets. Try again.')
    } finally {
      setLoadingMore(false)
    }
  }

  return (
    <>
      {error && <p className="board-message" role="alert">{error}</p>}
      {!tickets && !error && <p className="board-message" role="status">Loading tickets…</p>}
      <div className="employee-tickets">
        <h1>My Tickets</h1>
        {tickets?.items.length === 0 && <p>No tickets yet.</p>}
        {tickets?.items.map((item) => {
          const { id, ...card } = toCard(item)
          return (
            <KanbanCard
              key={id}
              {...card}
              status={ticketStatuses[item.status]}
              onClick={() => setSelectedId(id)}
            />
          )
        })}
        {hasMore && (
          <SubmitButton
            type="button"
            size="small"
            label={loadingMore ? 'Loading…' : 'Load more'}
            disabled={loadingMore}
            onClick={loadMore}
          />
        )}
      </div>
      <TicketDetailsModal
        ticketId={selectedId}
        onClose={() => setSelectedId(null)}
        onUnauthorized={onUnauthorized}
      />
    </>
  )
}

export default HomeEmployee
