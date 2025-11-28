# services/users_service/tests/test_users.py

from fastapi.testclient import TestClient
from services.users_service.app.main import app

client = TestClient(app)


def test_root_health():
    resp = client.get("/")
    assert resp.status_code == 200
    assert "Users service" in resp.json().get("message", "")


def test_register_and_login_user():
    # 1) Register
    payload = {
        "username": "testuser",
        "email": "testuser@example.com",
        "password": "StrongPass123!",
        "name": "Test User",
        "role": "regular"
    }

    r = client.post("/users/register", json=payload)
    assert r.status_code in (201, 200)

    # 2) Login
    login_payload = {
        "username": "testuser",
        "password": "StrongPass123!"
    }
    r2 = client.post("/users/login", data=login_payload)
    assert r2.status_code == 200
    data = r2.json()
    assert "access_token" in data
    assert data.get("token_type") == "bearer"
