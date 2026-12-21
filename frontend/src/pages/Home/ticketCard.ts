import { ticketCategories, ticketPriorities, type TicketListItem } from '../../types/tickets'

export const toCard = (item: TicketListItem) => ({
  id: item.id,
  title: item.title,
  category: ticketCategories[item.category],
  priority: ticketPriorities[item.priority],
  date: item.created_at,
})
