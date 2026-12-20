from datetime import UTC, datetime
from unittest.mock import Mock

import pytest
from sqlalchemy.dialects import sqlite
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.tickets.enums import TicketCategory, TicketPriority, TicketStatus
from app.tickets.models import Ticket, TicketStatusHistory
from app.users.model import User, UserRole

EMPLOYEE_ID = 12
SUPPORT_ID = 34
TICKET_ID = 56
IDEMPOTENCY_KEY = "5fb93091-fa23-4f3e-a63e-b89ab407980c"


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
        return {
            "Authorization": f"Bearer {create_access_token(user_id)}",
            "Idempotency-Key": IDEMPOTENCY_KEY,
        }

    return for_user


@pytest.mark.parametrize("at_length_limit", [False, True], ids=["trimmed", "max-length"])
def test_create_ticket_and_initial_history(client, db, auth_headers, payload, at_length_limit):
    title = "x" * 200 if at_length_limit else payload["title"]
    description = "x" * 5000 if at_length_limit else payload["description"]
    payload.update(title=f" {title} ", description=f" {description} ")

    db.execute.return_value.scalar_one_or_none.return_value = TICKET_ID
    started = datetime.now(UTC)

    response = client.post("/api/tickets", json=payload, headers=auth_headers(EMPLOYEE_ID))

    finished = datetime.now(UTC)
    assert response.status_code == 201
    db.get.assert_called_once_with(User, EMPLOYEE_ID)
    db.execute.assert_called_once()
    insert = db.execute.call_args.args[0].compile(dialect=sqlite.dialect())
    assert "ON CONFLICT (created_by_user_id, idempotency_key) DO NOTHING" in str(insert)
    db.add.assert_called_once()
    history = db.add.call_args.args[0]
    assert isinstance(history, TicketStatusHistory)
    db.commit.assert_called_once_with()
    assert history.status is TicketStatus.OPEN
    assert history.changed_by_user_id == EMPLOYEE_ID
    assert history.ticket_id == TICKET_ID
    assert started <= history.changed_at <= finished
    assert insert.params == {
        "title": title,
        "description": description,
        "category": TicketCategory.IT,
        "priority": TicketPriority.URGENT,
        "status": TicketStatus.OPEN,
        "created_by_user_id": EMPLOYEE_ID,
        "created_at": history.changed_at,
        "updated_at": history.changed_at,
        "idempotency_key": IDEMPOTENCY_KEY,
    }

    body = response.json()
    assert datetime.fromisoformat(body.pop("created_at")) == history.changed_at
    assert datetime.fromisoformat(body.pop("updated_at")) == history.changed_at
    assert body == {
        "id": TICKET_ID,
        "title": title,
        "description": description,
        "category": TicketCategory.IT.value,
        "priority": TicketPriority.URGENT.value,
        "status": TicketStatus.OPEN.value,
        "created_by_user_id": EMPLOYEE_ID,
    }


@pytest.mark.parametrize(
    ("user_id", "expected_status"),
    [(SUPPORT_ID, 403), (None, 401)],
    ids=["support", "unauthenticated"],
)
def test_create_ticket_requires_employee(client, db, auth_headers, payload, user_id, expected_status):
    headers = (
        auth_headers(user_id) if user_id is not None else {"Idempotency-Key": IDEMPOTENCY_KEY}
    )

    response = client.post("/api/tickets", json=payload, headers=headers)

    assert response.status_code == expected_status
    if expected_status == 401:
        assert response.headers["WWW-Authenticate"] == "Bearer"
    db.add.assert_not_called()
    db.commit.assert_not_called()


@pytest.fixture
def existing_ticket(db, payload):
    now = datetime(2026, 1, 2, tzinfo=UTC)
    ticket = Ticket(
        id=TICKET_ID,
        title=payload["title"],
        description=payload["description"],
        category=TicketCategory(payload["category"]),
        priority=TicketPriority(payload["priority"]),
        status=TicketStatus.IN_PROGRESS,
        created_by_user_id=EMPLOYEE_ID,
        idempotency_key=IDEMPOTENCY_KEY,
        created_at=now,
        updated_at=now,
    )
    db.execute.return_value.scalar_one_or_none.return_value = None
    db.execute.return_value.scalar_one.return_value = ticket
    return ticket


def test_create_ticket_replays_existing_ticket(client, db, auth_headers, payload, existing_ticket):
    response = client.post("/api/tickets", json=payload, headers=auth_headers(EMPLOYEE_ID))

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == existing_ticket.id
    assert body["status"] == TicketStatus.IN_PROGRESS.value
    assert "idempotency_key" not in body
    assert db.execute.call_count == 2
    lookup = db.execute.call_args.args[0].whereclause.compile(
        dialect=sqlite.dialect(), compile_kwargs={"literal_binds": True}
    )
    assert str(lookup) == (
        f"tickets.created_by_user_id = {EMPLOYEE_ID} "
        f"AND tickets.idempotency_key = '{IDEMPOTENCY_KEY}'"
    )
    db.add.assert_not_called()
    db.commit.assert_not_called()


def test_create_ticket_rejects_key_reuse_with_different_payload(
    client, db, auth_headers, payload, existing_ticket
):
    response = client.post(
        "/api/tickets",
        json={**payload, "title": "A different issue"},
        headers=auth_headers(EMPLOYEE_ID),
    )

    assert response.status_code == 409
    assert existing_ticket.title == payload["title"]
    db.add.assert_not_called()
    db.commit.assert_not_called()


@pytest.mark.parametrize("key", [None, "invalid-uuid"], ids=["missing", "invalid"])
def test_create_ticket_requires_valid_idempotency_key(client, db, auth_headers, payload, key):
    headers = auth_headers(EMPLOYEE_ID)
    if key is None:
        del headers["Idempotency-Key"]
    else:
        headers["Idempotency-Key"] = key

    response = client.post("/api/tickets", json=payload, headers=headers)

    assert response.status_code == 422
    assert any(
        error["loc"] == ["header", "Idempotency-Key"]
        for error in response.json()["detail"]
    )
    db.execute.assert_not_called()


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
