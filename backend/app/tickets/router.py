from fastapi import Query, Header, Response
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..auth.router import get_current_user
from ..core.database import get_db
from ..users.model import User, UserRole
from .schemas import TicketCreate, TicketPage, TicketResponse, TicketListQuery, TicketDetailResponse, TicketStatusUpdate, TicketStatusResponse
from .service import IdempotencyKeyConflict, create_ticket, list_visible_tickets, get_ticket_detail, update_ticket_status, InvalidTicketStatusTransition

router = APIRouter(prefix="/tickets", tags=["tickets"])

def require_employee(user: Annotated[User, Depends(get_current_user)]) -> User:
    if user.role != UserRole.EMPLOYEE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only employees can create tickets"
        )
    return user


@router.post("", status_code=status.HTTP_201_CREATED)
def post_ticket(
    data: TicketCreate,
    response: Response,
    employee: Annotated[User, Depends(require_employee)],
    db:Annotated[Session, Depends(get_db)],
    idempotency_key: Annotated[UUID, Header(alias="Idempotency-Key")]
) -> TicketResponse:
    try:
        ticket, created = create_ticket(
            db, data, employee.id, idempotency_key=str(idempotency_key)
        )
    except IdempotencyKeyConflict as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    if not created:
        response.status_code = status.HTTP_200_OK

    return ticket

@router.get("")
def get_tickets(filters: Annotated[TicketListQuery, Query()],user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> TicketPage:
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

@router.put("/{ticket_id}/status")
def put_ticket_status(ticket_id: int, data: TicketStatusUpdate, user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> TicketStatusResponse:
    if user.role != UserRole.SUPPORT:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only support users can update ticket status",
        )

    try:
        result = update_ticket_status(db, ticket_id=ticket_id, new_status=data.status, updated_by=user.id)
    except InvalidTicketStatusTransition as exc:
         raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found",
        )

    return result
