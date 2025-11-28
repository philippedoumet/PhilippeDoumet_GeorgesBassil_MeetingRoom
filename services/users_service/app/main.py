from fastapi import FastAPI

from .routers import router as users_router
from common.db.base import Base, engine


app = FastAPI(title="Smart Meeting Room - Users Service")


@app.on_event("startup")
def on_startup():
    # Import models so they are registered with SQLAlchemy's metadata
    from . import models

    Base.metadata.create_all(bind=engine)


app.include_router(users_router)


@app.get("/")
def root():
    return {"message": "Users service is running"}
