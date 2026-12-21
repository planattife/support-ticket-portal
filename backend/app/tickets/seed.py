from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import engine
from app.users.model import User

from .enums import TicketCategory, TicketPriority, TicketStatus
from .models import Ticket, TicketStatusHistory

USER_ID = 1
EXAMPLES = (
    ("The VPN disconnects during video calls.", TicketCategory.IT, TicketPriority.HIGH),
    ("The lights flicker in meeting room B.", TicketCategory.FACILITIES, TicketPriority.MEDIUM),
    ("I need a copy of the holiday policy.", TicketCategory.HR, TicketPriority.LOW),
    ("The shared printer is offline before a scheduled training.", TicketCategory.IT, TicketPriority.URGENT),
    ("The chair at desk 14 needs a replacement caster.", TicketCategory.FACILITIES, TicketPriority.LOW),
    ("Please update the emergency contact on my record.", TicketCategory.HR, TicketPriority.MEDIUM),
    ("I lost access to the shared project folder.", TicketCategory.IT, TicketPriority.HIGH),
    ("Water is leaking under the break room sink.", TicketCategory.FACILITIES, TicketPriority.URGENT),
    ("I have a question about my benefits enrollment.", TicketCategory.HR, TicketPriority.LOW),
    ("My laptop webcam is missing from the device list.", TicketCategory.IT, TicketPriority.MEDIUM),
)


def main() -> None:
    titles = [f"TicketExample{number:02d}" for number in range(1, len(EXAMPLES) + 1)]
    now = datetime.now(UTC)

    with Session(engine) as session, session.begin():
        if session.get(User, USER_ID) is None:
            raise SystemExit("User ID 1 does not exist. Run the user seed before seeding tickets.")

        existing_titles = set(session.scalars(
            select(Ticket.title).where(
                Ticket.created_by_user_id == USER_ID,
                Ticket.title.in_(titles),
            )
        ))
        tickets = [
            Ticket(
                title=title,
                description=description,
                category=category,
                priority=priority,
                status=TicketStatus.OPEN,
                created_by_user_id=USER_ID,
                created_at=now,
                updated_at=now,
                idempotency_key=None,
            )
            for title, (description, category, priority) in zip(titles, EXAMPLES, strict=True)
            if title not in existing_titles
        ]
        session.add_all(tickets)
        session.flush()
        session.add_all([
            TicketStatusHistory(
                ticket_id=ticket.id,
                status=TicketStatus.OPEN,
                changed_at=now,
                changed_by_user_id=USER_ID,
            )
            for ticket in tickets
        ])

    print(f"Created {len(tickets)} example tickets for user ID {USER_ID}.")


if __name__ == "__main__":
    main()
