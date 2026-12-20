import { useRef, useState } from 'react'
import FormComboBox from '../FormComboBox/FormComboBox'
import FormInput from '../FormInput/FormInput'
import FormLargeText from '../FormLargeText/FormLargeText'
import Modal from '../Modal/Modal'
import { getApiStatus } from '../../services/api'
import { createTicket } from '../../services/tickets'
import {
  ticketCategories,
  ticketPriorities,
  type TicketCreateRequest,
} from '../../types/tickets'
import './CreateTicketModal.css'

type CreateTicketModalProps = {
  open: boolean
  onClose: () => void
  onCreated: () => void
  onUnauthorized: () => void
}

const categoryOptions = Object.entries(ticketCategories).map(([value, label]) => ({ value, label }))
const priorityOptions = Object.entries(ticketPriorities).map(([value, label]) => ({ value, label }))

const CreateTicketModal = ({ open, onClose, onCreated, onUnauthorized }: CreateTicketModalProps) => {
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [formVersion, setFormVersion] = useState(0)
  const attempt = useRef<{ payload: string; key: string } | null>(null)

  const submitTicket = async (data: FormData) => {
    if (submitting) return

    const title = String(data.get('title') ?? '').trim()
    const description = String(data.get('description') ?? '').trim()
    const category = data.get('category')
    const priority = data.get('priority')

    if (!title || !description || !category || !priority) {
      setError('Enter a title and description and select a category and priority.')
      return
    }

    const ticket: TicketCreateRequest = {
      title,
      description,
      category: Number(category) as TicketCreateRequest['category'],
      priority: Number(priority) as TicketCreateRequest['priority'],
    }
    const payload = JSON.stringify(ticket)

    setSubmitting(true)
    setError('')
    try {
      if (attempt.current?.payload !== payload) {
        attempt.current = { payload, key: crypto.randomUUID() }
      }
      await createTicket(ticket, attempt.current.key)
      attempt.current = null
      setFormVersion((version) => version + 1)
      onCreated()
    } catch (error) {
      const status = getApiStatus(error)
      if (status === 401) {
        onUnauthorized()
      } else if (status === 409) {
        setError('This ticket was already created.')
      } else {
        setError('Unable to create the ticket. Try again.')
      }
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <Modal
      title="Create a Ticket"
      open={open}
      onClose={onClose}
      onSubmit={submitTicket}
      submitLabel={submitting ? 'Creating…' : 'Submit'}
      submitting={submitting}
    >
      <div className="create-ticket-fields" key={formVersion}>
        <FormInput label="Title" name="title" maxLength={200} required />
        <FormLargeText label="Description" name="description" maxLength={5000} required />
        <FormComboBox label="Category" name="category" options={categoryOptions} />
        <FormComboBox label="Priority" name="priority" options={priorityOptions} />
        {error && <div role="alert">{error}</div>}
      </div>
    </Modal>
  )
}

export default CreateTicketModal
