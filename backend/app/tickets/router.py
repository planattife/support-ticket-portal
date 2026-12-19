from fastapi import Query
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..auth.router import get_current_user
from ..core.database import get_db
from ..users.model import User, UserRole
from .schemas import TicketCreate, TicketResponse, TicketListItem, TicketListQuery, TicketDetailResponse
from .service import create_ticket, list_visible_tickets, get_ticket_detail

router = APIRouter(prefix="/tickets", tags=["tickets"])

def require_employee(user: Annotated[User, Depends(get_current_user)]) -> User:
    if user.role != UserRole.EMPLOYEE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only employees can create tickets"
        )
    return user


@router.post("", status_code=status.HTTP_201_CREATED)
def post_ticket(data: TicketCreate, employee: Annotated[User, Depends(require_employee)], db:Annotated[Session, Depends(get_db)]) -> TicketResponse:
    return create_ticket(db, data, employee.id)

@router.get("")
def get_tickets(filters: Annotated[TicketListQuery, Query()],user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> list[TicketListItem]:
    return list_visible_tickets(db, user, filters)

@router.get("/{ticket_id}")
def get_ticket(ticket_id: int, user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> TicketDetailResponse:
    ticket = get_ticket_detail(db, user, ticket_id)

    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found",
        )

    return ticket
