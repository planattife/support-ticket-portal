import { CiCalendar } from 'react-icons/ci'
import { formatDateTime } from '../../utils/formatDateTime'
import './KanbanCard.css'

type KanbanCardProps = {
  priority: 'Low' | 'Medium' | 'High' | 'Urgent'
  title: string
  category: string
  date: string
  onClick?: () => void
}

const KanbanCard = ({ priority, title, category, date, onClick }: KanbanCardProps) => {
  const Card = onClick ? 'button' : 'div'

  return (
    <Card
      className="kanban-card"
      type={onClick ? 'button' : undefined}
      aria-haspopup={onClick ? 'dialog' : undefined}
      onClick={onClick}
    >
      <span className="card-tags">
        <span className={`card-priority ${priority.toLowerCase()}`}>{priority}</span>
        <span className="card-category">{category}</span>
      </span>
      <span className="card-title">{title}</span>
      <span className="card-date">
        <CiCalendar className="calendar-icon" size={10} aria-hidden="true" />
        <time dateTime={date}>{formatDateTime(date)}</time>
      </span>
    </Card>
  )
}

export default KanbanCard
