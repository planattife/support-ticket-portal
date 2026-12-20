import { useState, type ComponentProps } from 'react'
import KanbanCard from '../KanbanCard/KanbanCard'
import KanbanLane from '../KanbanLane/KanbanLane'
import ReadModal from '../ReadModal/ReadModal'
import TicketDetails from '../TicketDetails/TicketDetails'

type KanbanBoardProps = ComponentProps<'div'> & {
  lanes: readonly {
    name: string
    cards: readonly ComponentProps<typeof KanbanCard>[]
  }[]
}

const KanbanBoard = ({ lanes, ...props }: KanbanBoardProps) => {
  const [detailsOpen, setDetailsOpen] = useState(false)
  const openDetails = () => setDetailsOpen(true)
  const closeDetails = () => setDetailsOpen(false)

  return (
    <>
      <div role="region" {...props}>
        {lanes.map(({ name, cards }) => (
          <KanbanLane key={name} name={name}>
            {cards.map((card) => (
              <KanbanCard key={card.title} {...card} onClick={openDetails} />
            ))}
          </KanbanLane>
        ))}
      </div>
      <ReadModal title="Ticket details" open={detailsOpen} onClose={closeDetails}>
        <TicketDetails />
      </ReadModal>
    </>
  )
}

export default KanbanBoard
