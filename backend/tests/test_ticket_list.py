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


def submitted_statement(db):
    db.scalars.assert_called_once()
    return db.scalars.call_args.args[0]


def submitted_where_clause(db):
    return str(
        submitted_statement(db).whereclause.compile(
            dialect=sqlite.dialect(), compile_kwargs={"literal_binds": True}
        )
    )


@pytest.mark.parametrize(
    ("params", "condition"),
    [
        ({"status": 1}, "tickets.status = 'OPEN'"),
        ({"category": 1}, "tickets.category = 'IT'"),
        ({"priority": 3}, "tickets.priority = 'HIGH'"),
        (
            {"status": 1, "category": 1, "priority": 3},
            "tickets.status = 'OPEN' AND tickets.category = 'IT' AND tickets.priority = 'HIGH'",
        ),
    ],
    ids=["status", "category", "priority", "combined"],
)
def test_support_ticket_filters_build_expected_where_clause(
    client, db, auth_headers, params, condition
):
    db.scalars.return_value = []
    response = client.get("/api/tickets", params=params, headers=auth_headers(SUPPORT_ID))

    assert response.status_code == 200
    assert submitted_where_clause(db) == condition


@pytest.mark.parametrize("sort_by", ["created_at", "priority"])
@pytest.mark.parametrize("sort_order", ["asc", "desc"])
def test_ticket_sort_uses_requested_direction_and_id_tie_breaker(
    client, db, auth_headers, sort_by, sort_order
):
    db.scalars.return_value = []
    response = client.get(
        "/api/tickets",
        params={"sort_by": sort_by, "sort_order": sort_order},
        headers=auth_headers(SUPPORT_ID),
    )

    assert response.status_code == 200
    query = submitted_statement(db).compile(dialect=sqlite.dialect())
    order_by = str(query).split("ORDER BY ", 1)[1]
    direction = sort_order.upper()
    primary, secondary = order_by.split(", ", 1)
    assert secondary == f"tickets.id {direction}"
    if sort_by == "created_at":
        assert primary == f"tickets.created_at {direction}"
    else:
        assert primary.startswith("CASE tickets.priority ")
        assert primary.endswith(f"END {direction}")


def test_priority_sort_maps_stored_enum_names_to_numeric_ranks(client, db, auth_headers):
    db.scalars.return_value = []
    response = client.get(
        "/api/tickets", params={"sort_by": "priority"}, headers=auth_headers(SUPPORT_ID)
    )

    assert response.status_code == 200
    query = submitted_statement(db).compile(dialect=sqlite.dialect())
    assert tuple(query.params[name] for name in query.positiontup) == (
        "LOW", 1, "MEDIUM", 2, "HIGH", 3, "URGENT", 4,
    )


@pytest.mark.parametrize(
    ("field", "value", "error_type"),
    [
        ("status", 99, "enum"),
        ("category", 99, "enum"),
        ("priority", 99, "enum"),
        ("sort_by", "title", "literal_error"),
        ("sort_order", "descending", "literal_error"),
    ],
)
def test_ticket_list_rejects_unsupported_query_values(
    client, db, auth_headers, field, value, error_type
):
    response = client.get(
        "/api/tickets", params={field: value}, headers=auth_headers(EMPLOYEE_ID)
    )

    assert response.status_code == 422
    assert any(
        error["loc"] == ["query", field] and error["type"] == error_type
        for error in response.json()["detail"]
    )
    db.scalars.assert_not_called()


def test_employee_scope_cannot_be_overridden_by_query_params(client, db, auth_headers):
    db.scalars.return_value = []
    response = client.get(
        "/api/tickets",
        params={
            "created_by_user_id": OTHER_EMPLOYEE_ID,
            "role": UserRole.SUPPORT.value,
            "status": TicketStatus.OPEN.value,
            "sort_by": "priority",
            "sort_order": "asc",
        },
        headers=auth_headers(EMPLOYEE_ID),
    )

    assert response.status_code == 200
    db.get.assert_called_once_with(User, EMPLOYEE_ID)
    assert submitted_where_clause(db) == (
        f"tickets.created_by_user_id = {EMPLOYEE_ID} AND tickets.status = 'OPEN'"
    )
