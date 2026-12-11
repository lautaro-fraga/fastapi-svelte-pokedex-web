from contextlib import asynccontextmanager

from fastapi import FastAPI

from core.config import settings
from core.dependencies import init_data_access_layer
from database.engine import get_engine, init_db
from database.seed.seeder import Seeder


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db(reset=settings.reset_db)
    Seeder(engine=get_engine()).seed_if_needed()
    init_data_access_layer()
    yield
