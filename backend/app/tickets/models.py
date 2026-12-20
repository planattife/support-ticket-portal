from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, Text, func
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column

from ..core.database import Base
from .enums import TicketCategory, TicketPriority, TicketStatus

ticket_status_type = SqlEnum(TicketStatus, name="ticket_status", create_constraint=True)
ticket_priority = SqlEnum(TicketPriority, name="ticket_priority", create_constraint=True)
ticket_category = SqlEnum(TicketCategory, name="ticket_category", create_constraint=True)

class Ticket(Base):
    __tablename__ = "tickets"
    __table_args__ = (
        Index(
            "uq_tickets_creator_idempotency_key",
            "created_by_user_id",
            "idempotency_key",
            unique=True,
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    category: Mapped[TicketCategory] = mapped_column(ticket_category)
    priority: Mapped[TicketPriority] = mapped_column(ticket_priority)
    status: Mapped[TicketStatus] = mapped_column(ticket_status_type)
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    idempotency_key: Mapped[str | None] = mapped_column(String(36), nullable=True)

class TicketStatusHistory(Base):
    __tablename__ = "ticket_status_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id"), index=True)
    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    status: Mapped[TicketStatus] = mapped_column(ticket_status_type)
    changed_by_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

