import { useEffect, useState } from 'react'
import KanbanBoard from '../../components/KanbanBoard/KanbanBoard'
import TicketDetailsModal from '../../components/TicketDetailsModal/TicketDetailsModal'
import { getApiStatus } from '../../services/api'
import { getTicketPage } from '../../services/tickets'
import { ticketStatusIds, ticketStatuses, type TicketListItem, type TicketPage, type TicketStatus } from '../../types/tickets'
import { toCard } from './ticketCard'

type LanePage = TicketPage & {
  loadingMore?: boolean
  changed?: boolean
}

const newestFirst = (first: TicketListItem, second: TicketListItem) => (
  second.created_at.localeCompare(first.created_at) || second.id - first.id
)

const HomeSupport = ({ onUnauthorized }: { onUnauthorized: () => void }) => {
  const [ticketsByLane, setTicketsByLane] = useState<LanePage[] | null>(null)
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true

    Promise.all(ticketStatusIds.map((status) => getTicketPage(1, status)))
      .then((lanes) => {
        if (active) setTicketsByLane(lanes)
      })
      .catch((error: unknown) => {
        if (!active) return
        if (getApiStatus(error) === 401) onUnauthorized()
        else setError('Unable to load tickets.')
      })

    return () => {
      active = false
    }
  }, [onUnauthorized])

  const loadMoreTickets = async (status: TicketStatus, index: number) => {
    const lane = ticketsByLane?.[index]
    if (!lane || lane.loadingMore) return

    setTicketsByLane((current) => current?.map((item, position) => (
      position === index ? { ...item, loadingMore: true } : item
    )) ?? null)
    setError('')
    try {
      const nextPage = lane.page + 1
      const firstPage = lane.changed ? 1 : nextPage
      const items = new Map(lane.items.map((item) => [item.id, item]))
      let result = lane

      for (let page = firstPage; page <= nextPage; page += 1) {
        result = await getTicketPage(page, status, lane.page_size)
        result.items.forEach((item) => items.set(item.id, item))
        if (result.page * result.page_size >= result.total) break
      }

      setTicketsByLane((current) => current?.map((item, position) => (
        position === index ? { ...result, items: [...items.values()].sort(newestFirst) } : item
      )) ?? null)
    } catch (error) {
      if (getApiStatus(error) === 401) onUnauthorized()
      else setError('Unable to load more ' + ticketStatuses[status] + ' tickets. Try again.')
      setTicketsByLane((current) => current?.map((item, position) => (
        position === index ? { ...item, loadingMore: false } : item
      )) ?? null)
    }
  }

  const moveTicket = (previousStatus: TicketStatus, updated: TicketListItem) => {
    setTicketsByLane((current) => current?.map((lane, index) => {
      const status = ticketStatusIds[index]
      if (status === previousStatus) {
        return {
          ...lane,
          items: lane.items.filter((item) => item.id !== updated.id),
          total: Math.max(0, lane.total - 1),
          changed: true,
        }
      }
      if (status === updated.status) {
        return {
          ...lane,
          items: [...lane.items, updated].sort(newestFirst),
          total: lane.total + 1,
          changed: true,
        }
      }
      return lane
    }) ?? null)
  }

  const lanes = ticketStatusIds.map((status, index) => {
    const lane = ticketsByLane?.[index]
    const hasMore = lane && lane.items.length < lane.total && (
      lane.changed || lane.page * lane.page_size < lane.total
    )
    return {
      name: ticketStatuses[status],
      cards: (lane?.items ?? []).map(toCard),
      onLoadMore: hasMore ? () => void loadMoreTickets(status, index) : undefined,
      loadingMore: lane?.loadingMore,
    }
  })

  return (
    <>
      {error && <p className="board-message" role="alert">{error}</p>}
      {!ticketsByLane && !error && <p className="board-message" role="status">Loading tickets…</p>}
      <KanbanBoard
        lanes={lanes}
        className="home-board"
        aria-label="Support tickets"
        onTicketSelect={setSelectedId}
      />
      <TicketDetailsModal
        ticketId={selectedId}
        onClose={() => setSelectedId(null)}
        onUnauthorized={onUnauthorized}
        onStatusUpdated={moveTicket}
        statusChangeDisabled={ticketsByLane?.some((lane) => lane.loadingMore)}
      />
    </>
  )
}

export default HomeSupport
