import { useState, type FormEvent } from 'react'
import { ticketCategories, ticketPriorities, ticketStatuses, type TicketFilters } from '../../types/tickets'
import FormComboBox from '../FormComboBox/FormComboBox'
import SubmitButton from '../SubmitButton/SubmitButton'
import './TicketFilterBar.css'

const statusOptions = [{ value: '', label: 'All statuses' }, ...Object.entries(ticketStatuses).map(
  ([value, label]) => ({ value, label }),
)]
const categoryOptions = [{ value: '', label: 'All categories' }, ...Object.entries(ticketCategories).map(
  ([value, label]) => ({ value, label }),
)]
const priorityOptions = [{ value: '', label: 'All priorities' }, ...Object.entries(ticketPriorities).map(
  ([value, label]) => ({ value, label }),
)]
const sortOptions = [
  { value: 'created_at', label: 'Created at' },
  { value: 'priority', label: 'Priority' },
]
const orderOptions = [
  { value: 'asc', label: 'Ascending' },
  { value: 'desc', label: 'Descending' },
]

const TicketFilterBar = ({ onApply }: { onApply: (filters: TicketFilters) => void }) => {
  const [resetCount, setResetCount] = useState(0)

  const applyFilters = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const data = new FormData(event.currentTarget)
    onApply({
      status: (Number(data.get('status')) || undefined) as TicketFilters['status'],
      category: (Number(data.get('category')) || undefined) as TicketFilters['category'],
      priority: (Number(data.get('priority')) || undefined) as TicketFilters['priority'],
      sort_by: data.get('sort_by') === 'priority' ? 'priority' : 'created_at',
      sort_order: data.get('sort_order') === 'asc' ? 'asc' : 'desc',
    })
  }

  const resetFilters = () => {
    setResetCount((count) => count + 1)
    onApply({})
  }

  return (
    <form className="ticket-filters" aria-label="Ticket filters" onSubmit={applyFilters}>
      <div className="filter-fields" key={resetCount}>
        <FormComboBox label="Status" name="status" options={statusOptions} />
        <FormComboBox label="Category" name="category" options={categoryOptions} />
        <FormComboBox label="Priority" name="priority" options={priorityOptions} />
        <FormComboBox label="Sort By" name="sort_by" options={sortOptions} defaultValue="created_at" />
        <FormComboBox label="Sort Order" name="sort_order" options={orderOptions} defaultValue="desc" />
      </div>
      <div className="filter-actions">
        <SubmitButton size="small" label="Apply" />
        <button type="button" className="filter-reset" onClick={resetFilters}>Reset</button>
      </div>
    </form>
  )
}

export default TicketFilterBar
