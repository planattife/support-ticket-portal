import FormComboBox from '../FormComboBox/FormComboBox'
import FormInput from '../FormInput/FormInput'
import FormLargeText from '../FormLargeText/FormLargeText'
import Modal from '../Modal/Modal'
import { ticketCategories, ticketPriorities } from '../../types/tickets'
import './CreateTicketModal.css'

type CreateTicketModalProps = {
  open: boolean
  onClose: () => void
}

const categoryOptions = Object.entries(ticketCategories).map(([value, label]) => ({ value, label }))
const priorityOptions = Object.entries(ticketPriorities).map(([value, label]) => ({ value, label }))

const CreateTicketModal = ({ open, onClose }: CreateTicketModalProps) => (
  <Modal title="Create a Ticket" open={open} onClose={onClose}>
    <div className="create-ticket-fields">
      <FormInput label="Title" name="title" />
      <FormLargeText label="Description" name="description" />
      <FormComboBox label="Category" name="category" options={categoryOptions} />
      <FormComboBox label="Priority" name="priority" options={priorityOptions} />
    </div>
  </Modal>
)

export default CreateTicketModal
