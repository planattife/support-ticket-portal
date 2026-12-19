from datetime import UTC, datetime
from unittest.mock import Mock, patch

import jwt
import pytest
from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.users.model import User, UserRole

PASSWORD = "test-password-for-demo-users"


@pytest.fixture(scope="module")
def password_hash():
    return PasswordHash.recommended().hash(PASSWORD)


@pytest.fixture
def db(app, monkeypatch):
    session = Mock(spec=Session)
    monkeypatch.setitem(app.dependency_overrides, get_db, lambda: session)
    return session


@pytest.mark.parametrize(
    ("user_id", "username", "role"),
    [
        (1, "demo_employee", UserRole.EMPLOYEE),
        (2, "demo_support", UserRole.SUPPORT),
    ],
)
def test_login_issues_access_token(client, db, jwt_secret, password_hash, user_id, username, role):
    user = User(id=user_id, username=username, role=role, password_hash=password_hash)
    db.scalar.return_value = user
    db.get.return_value = user
    started = int(datetime.now(UTC).timestamp())

    response = client.post("/api/auth/login", json={"username": username, "password": PASSWORD})

    finished = int(datetime.now(UTC).timestamp())
    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"access_token", "token_type"}
    assert body["token_type"] == "bearer"
    claims = jwt.decode(body["access_token"], jwt_secret, algorithms=["HS256"])
    assert set(claims) == {"sub", "exp"}
    assert claims["sub"] == str(user_id)
    assert started + 30 * 60 <= claims["exp"] <= finished + 30 * 60

    profile = client.get("/api/auth/me", headers={"Authorization": f"Bearer {body['access_token']}"})
    assert profile.status_code == 200
    assert profile.json() == {"username": username, "role": role.value}
    db.get.assert_called_once_with(User, user_id)


def test_login_passes_empty_hash_for_unknown_user(client, db):
    db.scalar.return_value = None

    with patch("app.auth.service.password_hasher.verify", return_value=False) as verify:
        response = client.post("/api/auth/login", json={"username": "unknown", "password": "wrong"})

    verify.assert_called_once_with("wrong", "")
    assert response.status_code == 401
    assert response.json() == {"detail": "Incorrect username or password"}
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_login_rejects_incorrect_password(client, db, password_hash):
    username = "demo_employee"
    db.scalar.return_value = User(
        username=username, password_hash=password_hash, role=UserRole.EMPLOYEE
    )

    response = client.post("/api/auth/login", json={"username": username, "password": "wrong"})

    assert response.status_code == 401
    assert response.json() == {"detail": "Incorrect username or password"}
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_expired_access_token_is_rejected(client, db, jwt_secret):
    token = jwt.encode({"sub": "1", "exp": 1}, jwt_secret, algorithm="HS256")

    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 401
    db.get.assert_not_called()
