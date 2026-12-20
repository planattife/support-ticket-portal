from datetime import datetime

from sqlalchemy import select, case, func
from sqlalchemy.orm import Session
from sqlalchemy.dialects.sqlite import insert

from .enums import TicketPriority, TicketStatus
from .models import Ticket, TicketStatusHistory
from .schemas import TicketListQuery, TicketCreate

def insert_ticket(db: Session, *, data: TicketCreate, employee_id: int, idempotency_key: str, now: datetime) -> int | None:
    command = (
        insert(Ticket)
        .values(
            title=data.title,
            description=data.description,
            category=data.category,
            priority=data.priority,
            status=TicketStatus.OPEN,
            created_by_user_id=employee_id,
            idempotency_key=idempotency_key,
            created_at=now,
            updated_at=now,
        )
        .on_conflict_do_nothing(
            index_elements=[Ticket.created_by_user_id, Ticket.idempotency_key]
        )
        .returning(Ticket.id)
    )

    return db.execute(command).scalar_one_or_none()

def get_ticket_by_idempotency_key(db: Session, *, employee_id, idempotency_key: str) -> Ticket:
    query = select(Ticket).where(Ticket.created_by_user_id == employee_id, Ticket.idempotency_key == idempotency_key,)
    return db.execute(query).scalar_one()

def list_tickets(db:Session, *, created_by_user_id: int | None, filters: TicketListQuery) -> tuple[list[Ticket], int]:
    query = select(Ticket)

    if created_by_user_id is not None:
        query  = query.where(Ticket.created_by_user_id == created_by_user_id)

    if filters.status is not None:
        query = query.where(Ticket.status == filters.status)

    if filters.category is not None:
        query = query.where(Ticket.category == filters.category)

    if filters.priority is not None:
        query = query.where(Ticket.priority == filters.priority)

    count_query = select(func.count()).select_from(query.subquery())
    total = db.execute(count_query).scalar_one()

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

    offset = (filters.page - 1) * filters.page_size
    page_query = query.offset(offset).limit(filters.page_size)
    items = list(db.scalars(page_query))

    return items, total

def get_ticket_detail(db: Session, *, ticket_id: int, created_by_user_id: int | None) -> Ticket | None:
    query = select(Ticket).where(Ticket.id == ticket_id)

    if created_by_user_id is not None:
        query = query.where(
            Ticket.created_by_user_id == created_by_user_id
        )

    return db.scalar(query)

def list_ticket_status_history(db: Session, *, ticket_id: int) -> list[TicketStatusHistory]:
    query = (select(TicketStatusHistory)
             .where(TicketStatusHistory.ticket_id == ticket_id)
             .order_by(TicketStatusHistory.changed_at.asc(), TicketStatusHistory.id.asc()))

    return list(db.scalars(query))