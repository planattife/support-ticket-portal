import { ticketCategories, ticketPriorities, ticketStatuses, type TicketDetail } from '../../types/tickets'
import { formatDateTime } from '../../utils/formatDateTime'
import ChangeLogTable from '../ChangeLogTable/ChangeLogTable'
import FormInput from '../FormInput/FormInput'
import FormLargeText from '../FormLargeText/FormLargeText'
import './TicketDetails.css'

const TicketDetails = ({ ticket }: { ticket: TicketDetail }) => (
  <div className="ticket-details">
    <FormInput label="Title" value={ticket.title} disabled />
    <FormLargeText label="Description" value={ticket.description} disabled />
    <div className="ticket-fields">
      <FormInput label="Ticket ID" value={ticket.id} disabled />
      <FormInput label="Category" value={ticketCategories[ticket.category]} disabled />
      <FormInput label="Priority" value={ticketPriorities[ticket.priority]} disabled />
      <FormInput label="Status" value={ticketStatuses[ticket.status]} disabled />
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
