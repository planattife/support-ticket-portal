import type {
  TicketCreateRequest,
  TicketDetail,
  TicketFilters,
  TicketPage,
  TicketResponse,
  TicketStatus,
  TicketStatusResponse,
} from '../types/tickets'
import { api } from './api'

export const getTicketPage = async (page: number, filters: TicketFilters = {}, pageSize = 10) => {
  const { data } = await api.get<TicketPage>('/api/tickets', {
    params: { ...filters, page, page_size: pageSize },
  })
  return data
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
