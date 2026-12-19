from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

TEST_JWT_SECRET = "local-test-signing-key-for-pytest-only"


@pytest.fixture
def jwt_secret():
    return TEST_JWT_SECRET


@pytest.fixture
def app(jwt_secret, monkeypatch):
    with patch("dotenv.dotenv_values", return_value={"JWT_SECRET": jwt_secret}):
        from app.core import security
        from app.main import app as fastapi_app

    monkeypatch.setattr(security, "JWT_SECRET", jwt_secret)
    return fastapi_app


@pytest.fixture
def client(app):
    with TestClient(app) as test_client:
        yield test_client
