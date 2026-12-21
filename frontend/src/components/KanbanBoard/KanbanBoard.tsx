import type { ComponentProps } from 'react'
import KanbanCard from '../KanbanCard/KanbanCard'
import KanbanLane from '../KanbanLane/KanbanLane'
import SubmitButton from '../SubmitButton/SubmitButton'

type KanbanBoardProps = ComponentProps<'div'> & {
  onTicketSelect: (id: number) => void
  lanes: readonly {
    name: string
    cards: readonly (Omit<ComponentProps<typeof KanbanCard>, 'onClick'> & { id: number })[]
    onLoadMore?: () => void
    loadingMore?: boolean
  }[]
}

const KanbanBoard = ({ lanes, onTicketSelect, ...props }: KanbanBoardProps) => (
  <div role="region" {...props}>
    {lanes.map(({ name, cards, onLoadMore, loadingMore }) => (
      <KanbanLane key={name} name={name}>
        {cards.map(({ id, ...card }) => (
          <KanbanCard key={id} {...card} onClick={() => onTicketSelect(id)} />
        ))}
        {onLoadMore && (
          <SubmitButton
            type="button"
            size="small"
            label={loadingMore ? 'Loading…' : 'Load more'}
            disabled={loadingMore}
            onClick={onLoadMore}
          />
        )}
      </KanbanLane>
    ))}
  </div>
)

export default KanbanBoard
