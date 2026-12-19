from datetime import UTC, datetime

from sqlalchemy.orm import Session

from .enums import TicketStatus
from .models import Ticket, TicketStatusHistory
from .schemas import TicketCreate, TicketResponse, TicketListItem, TicketListQuery

from ..users.model import User, UserRole
from .repository import list_tickets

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