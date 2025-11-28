from fastapi import FastAPI

from .routers import router as rooms_router
from common.db.base import Base, engine


app = FastAPI(title="Smart Meeting Room - Rooms Service")


@app.on_event("startup")
def on_startup():
    # Import models so they are registered with SQLAlchemy's metadata
    from . import models  # noqa: F401

    Base.metadata.create_all(bind=engine)


app.include_router(rooms_router)


@app.get("/")
def root():
    return {"message": "Rooms service is running"}
