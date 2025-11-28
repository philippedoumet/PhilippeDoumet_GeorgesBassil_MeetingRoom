from fastapi import FastAPI

from .routers import router as reviews_router
from common.db.base import Base, engine


app = FastAPI(title="Smart Meeting Room - Reviews Service")


@app.on_event("startup")
def on_startup():
    # Import models so they are registered with SQLAlchemy's metadata
    # Also import users & rooms models because of our foreign keys.
    from services.users_service.app import models as user_models  # noqa: F401
    from services.rooms_service.app import models as room_models  # noqa: F401
    from . import models as review_models  # noqa: F401

    Base.metadata.create_all(bind=engine)


app.include_router(reviews_router)


@app.get("/")
def root():
    return {"message": "Reviews service is running"}
