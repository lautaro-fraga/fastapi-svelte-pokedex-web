import os
import sys
from typing import Annotated, Generator
from sqlmodel import Session, create_engine
from fastapi import Depends
from sqlmodel import SQLModel

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(SCRIPT_PATH, ".."))
sys.path.insert(1, ROOT)

from database.database import Database
from database.seed import SeedDB

root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SQLITE_FILE_PATH = os.path.join(root, "database.db")

__engine = None
__database_instance = None


def init_db(full_restart: bool = False):
    """Initialises a new database or the available one. If file not availabe,
    it proceeds to create a new one..
    If parameter full_restart is True, it will RAW drop, create and seed all the tables

    In any case, it will call function seed_db() which will INSERT data if absent
    """
    global __engine
    __engine = create_engine(f"sqlite:///{SQLITE_FILE_PATH}", echo=True)
    if not os.path.exists(SQLITE_FILE_PATH):
        SQLModel.metadata.create_all(__engine)
    if full_restart:
        SQLModel.metadata.drop_all(__engine)
        SQLModel.metadata.create_all(__engine)
    seed_db()


def seed_db():
    sdb = SeedDB(engine=__engine)
    sdb.is_db_seeded()


def get_session() -> Generator[Session, None, None]:
    with Session(__engine) as session:
        yield session


def init_data_access_layer() -> Database:
    """Initialises class Database which operates over the real .DB file, functioning as a
    DATA ACCESS LAYER."""
    global __database_instance
    __database_instance = Database()


def get_DAL() -> Database:
    global __database_instance
    return __database_instance


SessionDep = Annotated[Session, Depends(get_session)]
DatabaseDep = Annotated[Database, Depends(get_DAL)]
