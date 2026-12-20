export const ticketStatuses = { 1: 'Open', 2: 'In Progress', 3: 'Resolved', 4: 'Closed' } as const
export const ticketCategories = { 1: 'IT', 2: 'Facilities', 3: 'HR' } as const
export const ticketPriorities = { 1: 'Low', 2: 'Medium', 3: 'High', 4: 'Urgent' } as const

export const ticketStatusIds = [1, 2, 3, 4] as const
export type TicketStatus = keyof typeof ticketStatuses

export type TicketListItem = {
  id: number
  title: string
  category: keyof typeof ticketCategories
  priority: keyof typeof ticketPriorities
  status: TicketStatus
  created_by_user_id: number
  created_at: string
  updated_at: string
}

export type TicketPage = {
  items: TicketListItem[]
  page: number
  page_size: number
  total: number
}

export type TicketDetail = TicketListItem & {
  description: string
  status_history: {
    id: number
    status: TicketStatus
    changed_at: string
    changed_by_user_id: number
  }[]
}
