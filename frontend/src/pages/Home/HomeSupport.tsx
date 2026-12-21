import { useEffect, useState } from 'react'
import KanbanBoard from '../../components/KanbanBoard/KanbanBoard'
import TicketDetailsModal from '../../components/TicketDetailsModal/TicketDetailsModal'
import { getApiStatus } from '../../services/api'
import { getTicketPage } from '../../services/tickets'
import {
  ticketStatusIds,
  ticketStatuses,
  type TicketFilters,
  type TicketListItem,
  type TicketPage,
  type TicketStatus,
} from '../../types/tickets'
import { toCard } from './ticketCard'

type LanePage = TicketPage & {
  loadingMore?: boolean
  changed?: boolean
}

const laneStatuses = (status?: TicketStatus) => status === undefined ? ticketStatusIds : [status]

type HomeSupportProps = {
  filters: TicketFilters
  onUnauthorized: () => void
}

const HomeSupport = ({ filters, onUnauthorized }: HomeSupportProps) => {
  const [ticketsByLane, setTicketsByLane] = useState<LanePage[] | null>(null)
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [error, setError] = useState('')
  const statuses = laneStatuses(filters.status)

  const compareTickets = (first: TicketListItem, second: TicketListItem) => {
    const comparison = filters.sort_by === 'priority'
      ? first.priority - second.priority
      : first.created_at.localeCompare(second.created_at)
    const direction = filters.sort_order === 'asc' ? 1 : -1
    return direction * (comparison || first.id - second.id)
  }

  useEffect(() => {
    let active = true

    Promise.all(laneStatuses(filters.status).map((status) => getTicketPage(1, { ...filters, status })))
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
  }, [filters, onUnauthorized])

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
        result = await getTicketPage(page, { ...filters, status }, lane.page_size)
        result.items.forEach((item) => items.set(item.id, item))
        if (result.page * result.page_size >= result.total) break
      }

      setTicketsByLane((current) => current?.map((item, position) => (
        position === index ? { ...result, items: [...items.values()].sort(compareTickets) } : item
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
      const status = statuses[index]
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
          items: [...lane.items, updated].sort(compareTickets),
          total: lane.total + 1,
          changed: true,
        }
      }
      return lane
    }) ?? null)
  }

  const lanes = statuses.map((status, index) => {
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
