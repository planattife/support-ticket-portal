from datetime import UTC, datetime
from unittest.mock import Mock

import pytest
from sqlalchemy.dialects import sqlite
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.tickets.enums import TicketCategory, TicketPriority, TicketStatus
from app.tickets.models import Ticket, TicketStatusHistory
from app.users.model import User, UserRole

TICKET_ID = 42
EMPLOYEE_ID = 12
OTHER_EMPLOYEE_ID = 34
SUPPORT_ID = 56
CREATED_AT = datetime(2026, 1, 2, 9, tzinfo=UTC)
UPDATED_AT = datetime(2026, 1, 3, 10, tzinfo=UTC)


@pytest.fixture
def db(app, monkeypatch):
    users = {
        EMPLOYEE_ID: User(id=EMPLOYEE_ID, role=UserRole.EMPLOYEE),
        OTHER_EMPLOYEE_ID: User(id=OTHER_EMPLOYEE_ID, role=UserRole.EMPLOYEE),
        SUPPORT_ID: User(id=SUPPORT_ID, role=UserRole.SUPPORT),
    }
    session = Mock(spec=Session)
    session.get.side_effect = lambda model, user_id: users.get(user_id)
    session.scalars.return_value = []
    monkeypatch.setitem(app.dependency_overrides, get_db, lambda: session)
    return session


@pytest.fixture
def auth_headers(app):
    from app.core.security import create_access_token

    def for_user(user_id):
        return {"Authorization": f"Bearer {create_access_token(user_id)}"}

    return for_user


@pytest.fixture
def ticket():
    return Ticket(
        id=TICKET_ID,
        title="VPN disconnects",
        description="The VPN disconnects immediately after signing in.",
        category=TicketCategory.IT,
        priority=TicketPriority.HIGH,
        status=TicketStatus.RESOLVED,
        created_by_user_id=EMPLOYEE_ID,
        created_at=CREATED_AT,
        updated_at=UPDATED_AT,
    )


def compiled_sql(statement):
    return str(
        statement.compile(dialect=sqlite.dialect(), compile_kwargs={"literal_binds": True})
    )


@pytest.mark.parametrize(
    ("user_id", "where_clause"),
    [
        (EMPLOYEE_ID, f"tickets.id = {TICKET_ID} AND tickets.created_by_user_id = {EMPLOYEE_ID}"),
        (SUPPORT_ID, f"tickets.id = {TICKET_ID}"),
    ],
    ids=["employee-own-ticket", "support-any-ticket"],
)
def test_visible_ticket_returns_full_details(client, db, auth_headers, ticket, user_id, where_clause):
    db.scalar.return_value = ticket

    response = client.get(f"/api/tickets/{TICKET_ID}", headers=auth_headers(user_id))

    assert response.status_code == 200
    db.get.assert_called_once_with(User, user_id)
    db.scalar.assert_called_once()
    assert compiled_sql(db.scalar.call_args.args[0]).split("WHERE ", 1)[1] == where_clause
    body = response.json()
    assert datetime.fromisoformat(body.pop("created_at")) == CREATED_AT
    assert datetime.fromisoformat(body.pop("updated_at")) == UPDATED_AT
    assert body == {
        "id": TICKET_ID,
        "title": ticket.title,
        "description": ticket.description,
        "category": TicketCategory.IT.value,
        "priority": TicketPriority.HIGH.value,
        "status": TicketStatus.RESOLVED.value,
        "created_by_user_id": EMPLOYEE_ID,
        "status_history": [],
    }


@pytest.mark.parametrize(
    ("user_id", "ticket_id", "where_clause"),
    [
        (
            OTHER_EMPLOYEE_ID,
            TICKET_ID,
            f"tickets.id = {TICKET_ID} AND tickets.created_by_user_id = {OTHER_EMPLOYEE_ID}",
        ),
        (SUPPORT_ID, 999, "tickets.id = 999"),
    ],
    ids=["another-employees-ticket", "missing-ticket"],
)
def test_inaccessible_ticket_returns_404_without_loading_history(
    client, db, auth_headers, user_id, ticket_id, where_clause
):
    db.scalar.return_value = None

    response = client.get(f"/api/tickets/{ticket_id}", headers=auth_headers(user_id))

    assert response.status_code == 404
    assert response.json() == {"detail": "Ticket not found"}
    db.get.assert_called_once_with(User, user_id)
    db.scalar.assert_called_once()
    assert compiled_sql(db.scalar.call_args.args[0]).split("WHERE ", 1)[1] == where_clause
    db.scalars.assert_not_called()


def test_ticket_history_maps_entries_and_queries_in_chronological_order(
    client, db, auth_headers, ticket
):
    db.scalar.return_value = ticket
    entries = [
        (10, TicketStatus.OPEN, CREATED_AT, EMPLOYEE_ID),
        (2, TicketStatus.IN_PROGRESS, UPDATED_AT, SUPPORT_ID),
        (3, TicketStatus.RESOLVED, UPDATED_AT, SUPPORT_ID),
    ]
    db.scalars.return_value = [
        TicketStatusHistory(
            id=history_id,
            ticket_id=TICKET_ID,
            status=status,
            changed_at=changed_at,
            changed_by_user_id=actor_id,
        )
        for history_id, status, changed_at, actor_id in entries
    ]

    response = client.get(f"/api/tickets/{TICKET_ID}", headers=auth_headers(EMPLOYEE_ID))

    assert response.status_code == 200
    db.scalars.assert_called_once()
    query = compiled_sql(db.scalars.call_args.args[0])
    assert query.split("WHERE ", 1)[1] == (
        f"ticket_status_history.ticket_id = {TICKET_ID} "
        "ORDER BY ticket_status_history.changed_at ASC, ticket_status_history.id ASC"
    )
    history = response.json()["status_history"]
    assert len(history) == len(entries)
    for item, (history_id, status, changed_at, actor_id) in zip(history, entries):
        assert datetime.fromisoformat(item.pop("changed_at")) == changed_at
        assert item == {
            "id": history_id,
            "status": status.value,
            "changed_by_user_id": actor_id,
        }
