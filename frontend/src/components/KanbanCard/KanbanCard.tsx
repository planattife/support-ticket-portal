import { CiCalendar } from 'react-icons/ci'
import './KanbanCard.css'

type KanbanCardProps = {
  priority: 'Low' | 'Medium' | 'High' | 'Urgent'
  title: string
  category: string
  date: string
}

const KanbanCard = ({ priority, title, category, date }: KanbanCardProps) => (
  <div className="kanban-card">
    <div className="card-tags">
      <div className={`card-priority ${priority.toLowerCase()}`}>{priority}</div>
      <div className="card-category">{category}</div>
    </div>
    <div className="card-title">{title}</div>
    <div className="card-date">
      <CiCalendar className="calendar-icon" size={10} aria-hidden="true" />
      {date}
    </div>
  </div>
)

export default KanbanCard
