from sqlalchemy import select, case
from sqlalchemy.orm import Session

from .enums import TicketPriority
from .models import Ticket
from .schemas import TicketListQuery

def list_tickets(db:Session, *, created_by_user_id: int | None, filters: TicketListQuery) -> list[Ticket]:
    query = select(Ticket)

    if created_by_user_id is not None:
        query  = query.where(Ticket.created_by_user_id == created_by_user_id)

    if filters.status is not None:
        query = query.where(Ticket.status == filters.status)

    if filters.category is not None:
        query = query.where(Ticket.category == filters.category)

    if filters.priority is not None:
        query = query.where(Ticket.priority == filters.priority)

    if filters.sort_by == "priority":
        sort_column = case(
            {priority.name: priority.value for priority in TicketPriority},
            value=Ticket.priority,
        )
    else:
        sort_column = Ticket.created_at

    if filters.sort_order == "asc":
        query = query.order_by(sort_column.asc(), Ticket.id.asc())
    else:
        query = query.order_by(sort_column.desc(), Ticket.id.desc())

    return list(db.scalars(query))
