import os
import tempfile

# Set before the app is imported, so tests never touch a real database.
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"
os.environ["JWT_SECRET"] = "test-secret-that-is-long-enough-for-hs256"
os.environ["HR_INVITE_CODE"] = "test-invite"

import pytest
from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app

PASSWORD = "Correct-Horse-9"


@pytest.fixture
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    return TestClient(app)


@pytest.fixture
def sign_up(client):
    """Register and sign in a user. Returns (user id, auth headers)."""

    def _sign_up(name, role="Employee"):
        body = {"name": name, "email": f"{name}@example.com", "password": PASSWORD, "role": role,
                "employee_id": f"E-{name}", "invite_code": "test-invite"}
        created = client.post("/auth/register", json=body)
        assert created.status_code == 201, created.text
        login = client.post("/auth/login", json={"email": body["email"], "password": PASSWORD})
        return created.json()["id"], {"Authorization": f"Bearer {login.json()['access_token']}"}

    return _sign_up
