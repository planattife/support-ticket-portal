import type { ReactNode } from 'react'
import './KanbanLane.css'

type KanbanLaneProps = {
  name: string
  children?: ReactNode
}

const KanbanLane = ({ name, children }: KanbanLaneProps) => (
  <div className="kanban-lane">
    <div className="lane-name">{name}</div>
    {children && <div className="lane-cards">{children}</div>}
  </div>
)

export default KanbanLane
