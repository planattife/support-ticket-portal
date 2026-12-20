import type {
  TicketCreateRequest,
  TicketDetail,
  TicketListItem,
  TicketPage,
  TicketResponse,
  TicketStatus,
  TicketStatusResponse,
} from '../types/tickets'
import { api } from './api'

const getTicketPage = async (page: number, status?: TicketStatus) => {
  const { data } = await api.get<TicketPage>('/api/tickets', {
    params: { status, page, page_size: 50 },
  })
  return data
}

export const getTickets = async (status?: TicketStatus) => {
  const firstPage = await getTicketPage(1, status)
  const tickets: TicketListItem[] = [...firstPage.items]
  const lastPage = Math.ceil(firstPage.total / firstPage.page_size)

  for (let page = 2; page <= lastPage; page += 1) {
    const result = await getTicketPage(page, status)
    tickets.push(...result.items)
  }

  return tickets
}

export const getTicketDetail = async (id: number) => {
  const { data } = await api.get<TicketDetail>(`/api/tickets/${id}`)
  return data
}

export const createTicket = async (ticket: TicketCreateRequest, idempotencyKey: string) => {
  const { data } = await api.post<TicketResponse>('/api/tickets', ticket, {
    headers: { 'Idempotency-Key': idempotencyKey },
  })
  return data
}

export const updateTicketStatus = async (id: number, status: TicketStatus) => {
  const { data } = await api.put<TicketStatusResponse>(
    `/api/tickets/${id}/status`,
    { status },
  )
  return data
}
