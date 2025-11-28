from fastapi import FastAPI

from .routers import router as bookings_router
from common.db.base import Base, engine


app = FastAPI(title="Smart Meeting Room - Bookings Service")


@app.on_event("startup")
def on_startup():
    # Import models so they are registered with SQLAlchemy's metadata
    # Import Users and Rooms models too, because we have FKs to users.id and rooms.id
    from services.users_service.app import models as user_models  # noqa: F401
    from services.rooms_service.app import models as room_models  # noqa: F401
    from . import models as booking_models  # noqa: F401

    Base.metadata.create_all(bind=engine)


app.include_router(bookings_router)


@app.get("/")
def root():
    return {"message": "Bookings service is running"}
