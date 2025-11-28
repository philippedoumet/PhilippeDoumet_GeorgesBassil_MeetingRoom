from fastapi.testclient import TestClient
from services.bookings_service.app.main import app

client = TestClient(app)


def test_root_health():
    resp = client.get("/")
    assert resp.status_code == 200
    assert "Bookings service" in resp.json().get("message", "")

