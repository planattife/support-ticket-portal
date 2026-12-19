from datetime import UTC, datetime
from unittest.mock import Mock, call

import pytest
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.tickets.enums import TicketCategory, TicketPriority, TicketStatus
from app.tickets.models import Ticket, TicketStatusHistory
from app.users.model import User, UserRole

EMPLOYEE_ID = 12
SUPPORT_ID = 34
TICKET_ID = 56


@pytest.fixture
def payload():
    return {
        "title": "Cannot connect to the VPN",
        "description": "The VPN disconnects after signing in.",
        "category": TicketCategory.IT.value,
        "priority": TicketPriority.URGENT.value,
    }


@pytest.fixture
def db(app, monkeypatch):
    users = {
        EMPLOYEE_ID: User(id=EMPLOYEE_ID, role=UserRole.EMPLOYEE),
        SUPPORT_ID: User(id=SUPPORT_ID, role=UserRole.SUPPORT),
    }
    session = Mock(spec=Session)
    session.get.side_effect = lambda model, user_id: users.get(user_id)
    monkeypatch.setitem(app.dependency_overrides, get_db, lambda: session)
    return session


@pytest.fixture
def auth_headers(app):
    from app.core.security import create_access_token

    def for_user(user_id):
        return {"Authorization": f"Bearer {create_access_token(user_id)}"}

    return for_user


@pytest.mark.parametrize("at_length_limit", [False, True], ids=["trimmed", "max-length"])
def test_create_ticket_and_initial_history(client, db, auth_headers, payload, at_length_limit):
    title = "x" * 200 if at_length_limit else payload["title"]
    description = "x" * 5000 if at_length_limit else payload["description"]
    payload.update(title=f" {title} ", description=f" {description} ")

    def assign_ticket_id():
        ticket = db.add.call_args.args[0]
        assert isinstance(ticket, Ticket)
        ticket.id = TICKET_ID

    db.flush.side_effect = assign_ticket_id
    started = datetime.now(UTC)

    response = client.post("/api/tickets", json=payload, headers=auth_headers(EMPLOYEE_ID))

    finished = datetime.now(UTC)
    assert response.status_code == 201
    db.get.assert_called_once_with(User, EMPLOYEE_ID)
    ticket, history = [entry.args[0] for entry in db.add.call_args_list]
    assert isinstance(history, TicketStatusHistory)
    assert db.method_calls == [
        call.get(User, EMPLOYEE_ID),
        call.add(ticket),
        call.flush(),
        call.add(history),
        call.commit(),
    ]
    assert ticket.status is history.status is TicketStatus.OPEN
    assert ticket.created_by_user_id == history.changed_by_user_id == EMPLOYEE_ID
    assert history.ticket_id == ticket.id == TICKET_ID
    assert started <= ticket.created_at == ticket.updated_at == history.changed_at <= finished

    body = response.json()
    assert datetime.fromisoformat(body.pop("created_at")) == ticket.created_at
    assert datetime.fromisoformat(body.pop("updated_at")) == ticket.updated_at
    assert body == {
        "id": TICKET_ID,
        "title": title,
        "description": description,
        "category": TicketCategory.IT.value,
        "priority": TicketPriority.URGENT.value,
        "status": TicketStatus.OPEN.value,
        "created_by_user_id": EMPLOYEE_ID,
    }
    assert (ticket.title, ticket.description) == (title, description)
    assert ticket.category is TicketCategory.IT
    assert ticket.priority is TicketPriority.URGENT


@pytest.mark.parametrize(
    ("user_id", "expected_status"),
    [(SUPPORT_ID, 403), (None, 401)],
    ids=["support", "unauthenticated"],
)
def test_create_ticket_requires_employee(client, db, auth_headers, payload, user_id, expected_status):
    headers = auth_headers(user_id) if user_id is not None else {}

    response = client.post("/api/tickets", json=payload, headers=headers)

    assert response.status_code == expected_status
    if expected_status == 401:
        assert response.headers["WWW-Authenticate"] == "Bearer"
    db.add.assert_not_called()
    db.commit.assert_not_called()


@pytest.mark.parametrize("field", ["title", "description", "category", "priority"])
def test_create_ticket_requires_each_field(client, db, auth_headers, payload, field):
    del payload[field]

    response = client.post("/api/tickets", json=payload, headers=auth_headers(EMPLOYEE_ID))

    assert response.status_code == 422
    assert any(
        error["loc"] == ["body", field] and error["type"] == "missing"
        for error in response.json()["detail"]
    )
    db.add.assert_not_called()
    db.commit.assert_not_called()


@pytest.mark.parametrize(
    ("field", "value", "error_type"),
    [
        ("title", " \t ", "string_too_short"),
        ("description", "\n ", "string_too_short"),
        ("title", "x" * 201, "string_too_long"),
        ("description", "x" * 5001, "string_too_long"),
        ("category", 4, "enum"),
        ("priority", 5, "enum"),
        ("created_by_user_id", SUPPORT_ID, "extra_forbidden"),
        ("status", TicketStatus.CLOSED.value, "extra_forbidden"),
        ("unexpected", "value", "extra_forbidden"),
    ],
    ids=[
        "blank-title", "blank-description", "long-title", "long-description",
        "invalid-category", "invalid-priority", "creator-key", "status-key", "unknown-key",
    ],
)
def test_create_ticket_rejects_invalid_fields(
    client, db, auth_headers, payload, field, value, error_type
):
    payload[field] = value

    response = client.post("/api/tickets", json=payload, headers=auth_headers(EMPLOYEE_ID))

    assert response.status_code == 422
    assert any(
        error["loc"] == ["body", field] and error["type"] == error_type
        for error in response.json()["detail"]
    )
    db.add.assert_not_called()
    db.commit.assert_not_called()
