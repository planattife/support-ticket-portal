import { ticketCategories, ticketPriorities, ticketStatusIds, ticketStatuses, type TicketDetail, type TicketStatus } from '../../types/tickets'
import { formatDateTime } from '../../utils/formatDateTime'
import ChangeLogTable from '../ChangeLogTable/ChangeLogTable'
import FormComboBox from '../FormComboBox/FormComboBox'
import FormInput from '../FormInput/FormInput'
import FormLargeText from '../FormLargeText/FormLargeText'
import './TicketDetails.css'

type TicketDetailsProps = {
  ticket: TicketDetail
  onStatusChange?: (status: TicketStatus) => void
  updatingStatus: boolean
}

const TicketDetails = ({ ticket, onStatusChange, updatingStatus }: TicketDetailsProps) => (
  <div className="ticket-details">
    <FormComboBox
      label="Status"
      name="status"
      value={String(ticket.status)}
      options={ticketStatusIds
        .filter((status) => status === ticket.status || status === ticket.status + 1)
        .map((status) => ({ value: String(status), label: ticketStatuses[status] }))}
      disabled={!onStatusChange || updatingStatus || ticket.status === 4}
      onChange={(value) => {
        const status = Number(value) as TicketStatus
        if (status !== ticket.status) onStatusChange?.(status)
      }}
    />
    <FormInput label="Title" value={ticket.title} disabled />
    <FormLargeText label="Description" value={ticket.description} disabled />
    <div className="ticket-fields">
      <FormInput label="Category" value={ticketCategories[ticket.category]} disabled />
      <FormInput label="Priority" value={ticketPriorities[ticket.priority]} disabled />
      <FormInput label="Created at" value={formatDateTime(ticket.created_at)} disabled />
      <FormInput label="Updated at" value={formatDateTime(ticket.updated_at)} disabled />
    </div>
    <div>
      <h2 className="ticket-history-title">Status history</h2>
      <ChangeLogTable
        entries={ticket.status_history.map((entry) => ({
          id: entry.id,
          status: ticketStatuses[entry.status],
          modifiedAt: entry.changed_at,
        }))}
      />
    </div>
  </div>
)

export default TicketDetails
