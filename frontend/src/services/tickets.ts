import type { TicketDetail, TicketListItem, TicketPage, TicketStatus } from '../types/tickets'
import { api } from './api'

const getTicketPage = async (status: TicketStatus, page: number) => {
  const { data } = await api.get<TicketPage>('/api/tickets', {
    params: { status, page, page_size: 50 },
  })
  return data
}

export const getTicketsByStatus = async (status: TicketStatus) => {
  const firstPage = await getTicketPage(status, 1)
  const tickets: TicketListItem[] = [...firstPage.items]
  const lastPage = Math.ceil(firstPage.total / firstPage.page_size)

  for (let page = 2; page <= lastPage; page += 1) {
    const result = await getTicketPage(status, page)
    tickets.push(...result.items)
  }

  return tickets
}

export const getTicketDetail = async (id: number) => {
  const { data } = await api.get<TicketDetail>(`/api/tickets/${id}`)
  return data
}
