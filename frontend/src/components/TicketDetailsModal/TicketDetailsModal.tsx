import { useEffect, useState } from 'react'
import { getApiStatus } from '../../services/api'
import { getTicketDetail, updateTicketStatus } from '../../services/tickets'
import type { TicketDetail, TicketStatus } from '../../types/tickets'
import ReadModal from '../ReadModal/ReadModal'
import TicketDetails from '../TicketDetails/TicketDetails'

type TicketDetailsModalProps = {
  ticketId: number | null
  onClose: () => void
  onUnauthorized: () => void
  onStatusUpdated?: (previousStatus: TicketStatus, ticket: TicketDetail) => void
  statusChangeDisabled?: boolean
}

const TicketDetailsModal = ({
  ticketId,
  onClose,
  onUnauthorized,
  onStatusUpdated,
  statusChangeDisabled = false,
}: TicketDetailsModalProps) => {
  const [ticket, setTicket] = useState<TicketDetail | null>(null)
  const [error, setError] = useState('')
  const [updating, setUpdating] = useState(false)

  useEffect(() => {
    if (ticketId === null) return
    let active = true

    getTicketDetail(ticketId)
      .then((result) => {
        if (active) setTicket(result)
      })
      .catch((error: unknown) => {
        if (!active) return
        const status = getApiStatus(error)
        if (status === 401) onUnauthorized()
        else setError(status === 404 ? 'Ticket not found.' : 'Unable to load ticket details.')
      })

    return () => {
      active = false
    }
  }, [ticketId, onUnauthorized])

  const close = () => {
    if (updating) return
    setTicket(null)
    setError('')
    onClose()
  }

  const changeStatus = async (status: TicketStatus) => {
    if (!ticket || !onStatusUpdated || updating || statusChangeDisabled) return

    setUpdating(true)
    setError('')
    try {
      const result = await updateTicketStatus(ticket.id, status)
      const updated = { ...ticket, ...result }
      setTicket(updated)
      onStatusUpdated(ticket.status, updated)

      try {
        setTicket(await getTicketDetail(updated.id))
      } catch (error) {
        if (getApiStatus(error) === 401) onUnauthorized()
        else setError('Status saved. Reopen the ticket to reload its history.')
      }
    } catch (error) {
      const status = getApiStatus(error)
      if (status === 401) onUnauthorized()
      else if (status === 409) setError('This status change is no longer allowed. Reopen the ticket to reload its status.')
      else if (status === 404) setError('Ticket not found.')
      else setError('Unable to update the ticket status.')
    } finally {
      setUpdating(false)
    }
  }

  return (
    <ReadModal title="Ticket details" open={ticketId !== null} onClose={close}>
      {error && <p role="alert">{error}</p>}
      {updating && <p role="status">Updating status…</p>}
      {ticketId !== null && !ticket && !error && <p role="status">Loading ticket…</p>}
      {ticket && (
        <TicketDetails
          ticket={ticket}
          updatingStatus={updating || statusChangeDisabled}
          onStatusChange={onStatusUpdated ? changeStatus : undefined}
        />
      )}
    </ReadModal>
  )
}

export default TicketDetailsModal
