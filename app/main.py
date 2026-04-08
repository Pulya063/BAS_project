from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import api_router
from app.core.db import Base, engine
from app.core.logging import setup_logging

setup_logging()


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Для локального старта это удобнее, чем заставлять сразу гонять Alembic.
    # Для production лучше держать схему через миграции.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="BAS Retail Automation Service", lifespan=lifespan)
app.include_router(api_router)
