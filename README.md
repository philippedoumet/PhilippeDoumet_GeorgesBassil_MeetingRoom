# Smart Meeting Room Microservices

## 1. Architecture

- **Users service (8001):**
  - Manages user registration, login, roles (admin / regular).
- **Rooms service (8002):**
  - CRUD for meeting rooms (name, location, capacity, equipment, status).
- **Bookings service (8003):**
  - Manages room bookings by users.
- **Reviews service (8004):**
  - Manages reviews and ratings for rooms.

All services use:
- FastAPI
- PostgreSQL (via Docker container `smartmeetingroom_db`)
- SQLAlchemy ORM

## 2. How to run (Docker)

```bash
docker compose up --build
