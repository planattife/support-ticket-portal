from datetime import UTC, datetime

from sqlalchemy.orm import Session

from .enums import TicketStatus
from .models import Ticket, TicketStatusHistory
from .schemas import TicketCreate, TicketResponse, TicketListItem, TicketListQuery, TicketDetailResponse

from ..users.model import User, UserRole
from .repository import list_ticket_status_history, list_tickets
from .repository import get_ticket_detail as get_ticket_detail_from_repository

def create_ticket(db: Session, data: TicketCreate, employee_id: int) -> TicketResponse:
    now = datetime.now(UTC)

    ticket = Ticket(
        title=data.title,
        description=data.description,
        category=data.category,
        priority=data.priority,
        status=TicketStatus.OPEN,
        created_by_user_id=employee_id,
        created_at=now,
        updated_at=now,
    )
    db.add(ticket)
    db.flush()

    status_history = TicketStatusHistory(
            ticket_id=ticket.id,
            changed_at=now,
            status=TicketStatus.OPEN,
            changed_by_user_id=employee_id,
        )

    db.add(status_history)

    response = TicketResponse.model_validate(ticket)
    db.commit()
    return response

def list_visible_tickets(db: Session, user: User, filters: TicketListQuery) -> list[TicketListItem]:
    created_by = None if user.role == UserRole.SUPPORT else user.id
    tickets = list_tickets(db, created_by_user_id=created_by, filters=filters)
    return [TicketListItem.model_validate(ticket) for ticket in tickets]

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
