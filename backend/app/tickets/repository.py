from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Ticket

def list_tickets(db:Session, *, created_by_user_id: int | None) -> list[Ticket]:
    query = select(Ticket)

    if created_by_user_id is not None:
        query  = query.where(Ticket.created_by_user_id == created_by_user_id)

    query = query.order_by(Ticket.created_at.desc(), Ticket.id.desc())

    return list(db.scalars(query))