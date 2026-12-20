from datetime import UTC, datetime

from sqlalchemy.orm import Session

from .enums import TicketStatus
from .models import Ticket, TicketStatusHistory
from .schemas import TicketCreate, TicketResponse, TicketListItem, TicketListQuery, TicketDetailResponse, TicketStatusResponse, TicketPage

from ..users.model import User, UserRole
from .repository import list_ticket_status_history, list_tickets, get_ticket_by_idempotency_key, insert_ticket, get_ticket_detail as get_ticket_detail_from_repository

NEXT_STATUS = {
    TicketStatus.OPEN: TicketStatus.IN_PROGRESS,
    TicketStatus.IN_PROGRESS: TicketStatus.RESOLVED,
    TicketStatus.RESOLVED: TicketStatus.CLOSED,
}

class InvalidTicketStatusTransition(Exception):
    pass

class IdempotencyKeyConflict(Exception):
    pass

def create_ticket(db: Session, data: TicketCreate, employee_id: int, idempotency_key: str) -> tuple[TicketResponse, bool]:
    now = datetime.now(UTC)

    ticket_id = insert_ticket(
        db,
        data=data,
        employee_id=employee_id,
        idempotency_key=idempotency_key,
        now=now,
    )

    if ticket_id is None:
        existing = get_ticket_by_idempotency_key(db, employee_id=employee_id, idempotency_key=idempotency_key)

        if (
            existing.title != data.title
            or existing.description != data.description
            or existing.category != data.category
            or existing.priority != data.priority
        ):
            raise IdempotencyKeyConflict(
                "Idempotency key already used for different ticket detais."
            )

        return TicketResponse.model_validate(existing), False
    
    status_history = TicketStatusHistory(
            ticket_id=ticket_id,
            changed_at=now,
            status=TicketStatus.OPEN,
            changed_by_user_id=employee_id,
        )

    db.add(status_history)

    response = TicketResponse(
        id=ticket_id,
        title=data.title,
        description=data.description,
        category=data.category,
        priority=data.priority,
        status=TicketStatus.OPEN,
        created_by_user_id=employee_id,
        created_at=now,
        updated_at=now,
    )
    db.commit()
    return response, True

def list_visible_tickets(db: Session, user: User, filters: TicketListQuery) -> TicketPage:
    created_by = None if user.role == UserRole.SUPPORT else user.id
    tickets, total = list_tickets(db, created_by_user_id=created_by, filters=filters)
    
    return TicketPage(
        items=[TicketListItem.model_validate(ticket) for ticket in tickets],
        page=filters.page,
        page_size=filters.page_size,
        total=total,
    )

def get_ticket_detail(db: Session, user: User, ticket_id: int) -> TicketDetailResponse | None:
    created_by = None if user.role == UserRole.SUPPORT else user.id
    ticket = get_ticket_detail_from_repository(
        db, ticket_id=ticket_id, created_by_user_id=created_by
    )

    if ticket is None:
        return None

    history = list_ticket_status_history(db, ticket_id=ticket_id)

    return TicketDetailResponse(
        id=ticket.id,
        title=ticket.title,
        description=ticket.description,
        category=ticket.category,
        priority=ticket.priority,
        status=ticket.status,
        created_by_user_id=ticket.created_by_user_id,
        created_at=ticket.created_at,
        updated_at=ticket.updated_at,
        status_history=history,
    )

def update_ticket_status(db: Session, *, ticket_id: int, new_status: TicketStatus, updated_by: int) -> TicketStatusResponse | None:
    ticket = get_ticket_detail_from_repository(db, ticket_id=ticket_id, created_by_user_id=None)

    if ticket is None:
        return None

    current_status = ticket.status

    if new_status == current_status:
        return TicketStatusResponse(id=ticket.id, status=current_status, updated_at=ticket.updated_at)

    if NEXT_STATUS.get(current_status) != new_status:
        raise InvalidTicketStatusTransition(f"Cannot change ticket status to {new_status.name}")

    now = datetime.now(UTC)
    ticket.status = new_status
    ticket.updated_at = now

    db.add(
        TicketStatusHistory(
            ticket_id=ticket.id,
            status=new_status,
            changed_at=now,
            changed_by_user_id=updated_by,
        )
    )

    response = TicketStatusResponse(
        id=ticket.id,
        status=new_status,
        updated_at=now,
    )

    db.commit()
    return response
