from datetime import UTC, datetime
from unittest.mock import Mock

import pytest
from sqlalchemy.dialects import sqlite
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.tickets.enums import TicketStatus
from app.tickets.models import Ticket, TicketStatusHistory
from app.users.model import User, UserRole

TICKET_ID = 42
EMPLOYEE_ID = 12
SUPPORT_ID = 56
UPDATED_AT = datetime(2026, 1, 2, 9, tzinfo=UTC)
STATUS_URL = f"/api/tickets/{TICKET_ID}/status"


@pytest.fixture
def ticket():
    return Ticket(
        id=TICKET_ID,
        created_by_user_id=EMPLOYEE_ID,
        status=TicketStatus.OPEN,
        updated_at=UPDATED_AT,
    )


@pytest.fixture
def db(app, monkeypatch, ticket):
    users = {
        EMPLOYEE_ID: User(id=EMPLOYEE_ID, role=UserRole.EMPLOYEE),
        SUPPORT_ID: User(id=SUPPORT_ID, role=UserRole.SUPPORT),
    }
    session = Mock(spec=Session)
    session.get.side_effect = lambda model, user_id: users.get(user_id)
    session.scalar.return_value = ticket
    monkeypatch.setitem(app.dependency_overrides, get_db, lambda: session)
    return session


@pytest.fixture
def auth_headers(app):
    from app.core.security import create_access_token

    def for_user(user_id):
        return {"Authorization": f"Bearer {create_access_token(user_id)}"}

    return for_user


@pytest.mark.parametrize(
    ("current_status", "new_status"),
    [
        (TicketStatus.OPEN, TicketStatus.IN_PROGRESS),
        (TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED),
        (TicketStatus.RESOLVED, TicketStatus.CLOSED),
    ],
    ids=["start-progress", "resolve", "close"],
)
def test_support_can_advance_ticket_and_record_history(
    client, db, auth_headers, ticket, current_status, new_status
):
    ticket.status = current_status
    started = datetime.now(UTC)

    response = client.put(
        STATUS_URL, json={"status": new_status.value}, headers=auth_headers(SUPPORT_ID)
    )

    finished = datetime.now(UTC)
    assert response.status_code == 200
    db.get.assert_called_once_with(User, SUPPORT_ID)
    db.scalar.assert_called_once()
    statement = db.scalar.call_args.args[0]
    where_clause = statement.whereclause.compile(
        dialect=sqlite.dialect(), compile_kwargs={"literal_binds": True}
    )
    assert str(where_clause) == f"tickets.id = {TICKET_ID}"
    assert ticket.status is new_status
    assert started <= ticket.updated_at <= finished
    db.add.assert_called_once()
    history = db.add.call_args.args[0]
    assert isinstance(history, TicketStatusHistory)
    assert history.ticket_id == TICKET_ID
    assert history.status is new_status
    assert history.changed_by_user_id == SUPPORT_ID
    assert history.changed_at == ticket.updated_at
    db.commit.assert_called_once_with()

    body = response.json()
    assert datetime.fromisoformat(body.pop("updated_at")) == ticket.updated_at
    assert body == {"id": TICKET_ID, "status": new_status.value}


@pytest.mark.parametrize("current_status", list(TicketStatus), ids=lambda status: status.name)
def test_requesting_current_status_preserves_timestamp_and_history(
    client, db, auth_headers, ticket, current_status
):
    ticket.status = current_status

    response = client.put(
        STATUS_URL, json={"status": current_status.value}, headers=auth_headers(SUPPORT_ID)
    )

    assert response.status_code == 200
    body = response.json()
    assert datetime.fromisoformat(body.pop("updated_at")) == UPDATED_AT
    assert body == {"id": TICKET_ID, "status": current_status.value}
    assert ticket.status is current_status
    assert ticket.updated_at == UPDATED_AT
    db.add.assert_not_called()
    db.commit.assert_not_called()


@pytest.mark.parametrize(
    ("current_status", "new_status"),
    [
        (TicketStatus.IN_PROGRESS, TicketStatus.OPEN),
        (TicketStatus.OPEN, TicketStatus.RESOLVED),
        (TicketStatus.IN_PROGRESS, TicketStatus.CLOSED),
        (TicketStatus.CLOSED, TicketStatus.IN_PROGRESS),
    ],
    ids=["backwards", "skip-in-progress", "skip-resolved", "reopen"],
)
def test_invalid_transition_leaves_ticket_unchanged(
    client, db, auth_headers, ticket, current_status, new_status
):
    ticket.status = current_status

    response = client.put(
        STATUS_URL, json={"status": new_status.value}, headers=auth_headers(SUPPORT_ID)
    )

    assert response.status_code == 409
    assert ticket.status is current_status
    assert ticket.updated_at == UPDATED_AT
    db.add.assert_not_called()
    db.commit.assert_not_called()


def test_unknown_ticket_returns_404(client, db, auth_headers):
    db.scalar.return_value = None

    response = client.put(
        STATUS_URL,
        json={"status": TicketStatus.IN_PROGRESS.value},
        headers=auth_headers(SUPPORT_ID),
    )

    assert response.status_code == 404
    db.add.assert_not_called()
    db.commit.assert_not_called()


@pytest.mark.parametrize(
    ("user_id", "expected_status"),
    [(EMPLOYEE_ID, 403), (None, 401)],
    ids=["employee", "unauthenticated"],
)
def test_ticket_status_update_requires_support(client, db, auth_headers, user_id, expected_status):
    headers = auth_headers(user_id) if user_id is not None else {}

    response = client.put(
        STATUS_URL, json={"status": TicketStatus.IN_PROGRESS.value}, headers=headers
    )

    assert response.status_code == expected_status
    db.scalar.assert_not_called()
    db.add.assert_not_called()
    db.commit.assert_not_called()


@pytest.mark.parametrize(
    ("payload", "field", "error_type"),
    [
        ({}, "status", "missing"),
        ({"status": 99}, "status", "enum"),
        ({"status": 2, "changed_by_user_id": EMPLOYEE_ID}, "changed_by_user_id", "extra_forbidden"),
    ],
    ids=["missing-status", "invalid-status", "client-supplied-actor"],
)
def test_ticket_status_payload_validation(client, db, auth_headers, payload, field, error_type):
    response = client.put(STATUS_URL, json=payload, headers=auth_headers(SUPPORT_ID))

    assert response.status_code == 422
    assert any(
        error["loc"] == ["body", field] and error["type"] == error_type
        for error in response.json()["detail"]
    )
    db.scalar.assert_not_called()
    db.add.assert_not_called()
    db.commit.assert_not_called()
