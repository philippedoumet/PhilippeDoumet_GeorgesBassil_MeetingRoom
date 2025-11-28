from fastapi.testclient import TestClient
from services.rooms_service.app.main import app

client = TestClient(app)


def test_root_health():
    resp = client.get("/")
    assert resp.status_code == 200
    assert "Rooms service" in resp.json().get("message", "")


def test_create_room():
    room_payload = {
        "name": "Test Room 1",
        "location": "Building A - Floor 1",
        "capacity": 6,
        "equipment": "TV, Whiteboard",
        "status": "available"
    }

    r = client.post("/rooms", json=room_payload)
    # If /rooms is protected with auth, this will fail until you inject a token
    assert r.status_code in (200, 201)
    data = r.json()
    assert data["name"] == room_payload["name"]
    assert data["status"] == "available"
