from datetime import UTC, datetime
from unittest.mock import Mock

import pytest
from sqlalchemy.dialects import sqlite
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.tickets.enums import TicketCategory, TicketPriority, TicketStatus
from app.tickets.models import Ticket
from app.users.model import User, UserRole

EMPLOYEE_ID = 12
OTHER_EMPLOYEE_ID = 34
SUPPORT_ID = 56


@pytest.fixture
def db(app, monkeypatch):
    users = {
        EMPLOYEE_ID: User(id=EMPLOYEE_ID, role=UserRole.EMPLOYEE),
        SUPPORT_ID: User(id=SUPPORT_ID, role=UserRole.SUPPORT),
    }
    session = Mock(spec=Session)
    session.get.side_effect = lambda model, user_id: users[user_id]
    monkeypatch.setitem(app.dependency_overrides, get_db, lambda: session)
    return session


@pytest.fixture
def auth_headers(app):
    from app.core.security import create_access_token

    def for_user(user_id):
        return {"Authorization": f"Bearer {create_access_token(user_id)}"}

    return for_user


def test_employee_list_filters_by_authenticated_user(client, db, auth_headers):
    created_at = datetime(2026, 1, 2, 9, tzinfo=UTC)
    updated_at = datetime(2026, 1, 3, 10, tzinfo=UTC)
    db.scalars.return_value = [
        Ticket(
            id=1,
            title="VPN disconnects",
            description="Full details",
            category=TicketCategory.IT,
            priority=TicketPriority.HIGH,
            status=TicketStatus.OPEN,
            created_by_user_id=EMPLOYEE_ID,
            created_at=created_at,
            updated_at=updated_at,
        )
    ]

    response = client.get("/api/tickets", headers=auth_headers(EMPLOYEE_ID))

    assert response.status_code == 200
    db.get.assert_called_once_with(User, EMPLOYEE_ID)
    db.scalars.assert_called_once()
    statement = db.scalars.call_args.args[0]
    query = statement.compile(dialect=sqlite.dialect())
    assert "WHERE tickets.created_by_user_id = ?" in str(query)
    assert list(query.params.values()) == [EMPLOYEE_ID]
    assert "ORDER BY tickets.created_at DESC, tickets.id DESC" in str(query)
    assert len(response.json()) == 1
    item = response.json()[0]
    assert datetime.fromisoformat(item.pop("created_at")) == created_at
    assert datetime.fromisoformat(item.pop("updated_at")) == updated_at
    assert item == {
        "id": 1,
        "title": "VPN disconnects",
        "category": TicketCategory.IT.value,
        "priority": TicketPriority.HIGH.value,
        "status": TicketStatus.OPEN.value,
        "created_by_user_id": EMPLOYEE_ID,
    }


def test_support_list_has_no_creator_or_status_filter(client, db, auth_headers):
    db.scalars.return_value = [
        Ticket(
            id=2,
            title="Closed ticket",
            category=TicketCategory.FACILITIES,
            priority=TicketPriority.LOW,
            status=TicketStatus.CLOSED,
            created_by_user_id=OTHER_EMPLOYEE_ID,
            created_at=datetime(2026, 1, 3, tzinfo=UTC),
            updated_at=datetime(2026, 1, 3, tzinfo=UTC),
        ),
        Ticket(
            id=1,
            title="Open ticket",
            category=TicketCategory.IT,
            priority=TicketPriority.HIGH,
            status=TicketStatus.OPEN,
            created_by_user_id=EMPLOYEE_ID,
            created_at=datetime(2026, 1, 2, tzinfo=UTC),
            updated_at=datetime(2026, 1, 2, tzinfo=UTC),
        ),
    ]

    response = client.get("/api/tickets", headers=auth_headers(SUPPORT_ID))

    assert response.status_code == 200
    db.get.assert_called_once_with(User, SUPPORT_ID)
    db.scalars.assert_called_once()
    statement = db.scalars.call_args.args[0]
    query = str(statement.compile(dialect=sqlite.dialect()))
    assert "WHERE" not in query
    assert "ORDER BY tickets.created_at DESC, tickets.id DESC" in query
    assert [
        (item["id"], item["created_by_user_id"], item["status"])
        for item in response.json()
    ] == [
        (2, OTHER_EMPLOYEE_ID, TicketStatus.CLOSED.value),
        (1, EMPLOYEE_ID, TicketStatus.OPEN.value),
    ]


@pytest.mark.parametrize("user_id", [EMPLOYEE_ID, SUPPORT_ID], ids=["employee", "support"])
def test_ticket_list_returns_empty_collection(client, db, auth_headers, user_id):
    db.scalars.return_value = []

    response = client.get("/api/tickets", headers=auth_headers(user_id))

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize(
    "headers", [{}, {"Authorization": "Bearer invalid"}], ids=["missing", "invalid"]
)
def test_ticket_list_requires_valid_token(client, db, headers):
    response = client.get("/api/tickets", headers=headers)

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"
    db.get.assert_not_called()
    db.scalars.assert_not_called()
