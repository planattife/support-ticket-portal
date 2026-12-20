import { formatDateTime } from '../../utils/formatDateTime'
import ChangeLogTable from '../ChangeLogTable/ChangeLogTable'
import FormInput from '../FormInput/FormInput'
import FormLargeText from '../FormLargeText/FormLargeText'
import './TicketDetails.css'

const history = [
  { id: 1, status: 'Open', modifiedAt: '2026-12-19T14:33:43.666699Z' },
  { id: 3, status: 'In Progress', modifiedAt: '2026-12-19T19:45:36.602524Z' },
  { id: 4, status: 'Resolved', modifiedAt: '2026-12-19T19:46:01.326004Z' },
  { id: 5, status: 'Closed', modifiedAt: '2026-12-19T19:46:22.344263Z' },
]

const TicketDetails = () => (
  <div className="ticket-details">
    <FormInput label="Title" value="Ticket Test" disabled />
    <FormLargeText
      label="Description"
      value="My VPN is not working and it is preventing me to work"
      disabled
    />
    <div className="ticket-fields">
      <FormInput label="Ticket ID" value="1" disabled />
      <FormInput label="Category" value="IT" disabled />
      <FormInput label="Priority" value="Low" disabled />
      <FormInput label="Status" value="Closed" disabled />
      <FormInput
        label="Created at"
        value={formatDateTime('2026-12-19T14:33:43.666699Z')}
        disabled
      />
      <FormInput
        label="Updated at"
        value={formatDateTime('2026-12-19T19:46:22.344263Z')}
        disabled
      />
    </div>
    <div>
      <h2 className="ticket-history-title">Status history</h2>
      <ChangeLogTable entries={history} />
    </div>
  </div>
)

export default TicketDetails
