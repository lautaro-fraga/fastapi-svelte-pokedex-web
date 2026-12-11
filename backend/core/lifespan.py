from contextlib import asynccontextmanager

from fastapi import FastAPI

from core.config import settings
from core.dependencies import init_data_access_layer
from database.engine import get_engine, init_db
from database.seed.seeder import SeedDB


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db(reset=settings.reset_db)
    SeedDB(engine=get_engine()).is_db_seeded()
    init_data_access_layer()
    yield
