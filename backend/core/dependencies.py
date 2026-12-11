from typing import Annotated, Optional

from fastapi import Depends
from sqlmodel import Session

from database import Database
from database.engine import get_session

_database_instance: Optional[Database] = None


def init_data_access_layer() -> Database:
    """Initialize the Database data access layer instance."""
    global _database_instance
    _database_instance = Database()
    return _database_instance


def get_database() -> Database:
    global _database_instance
    if _database_instance is None:
        _database_instance = Database()
    return _database_instance


SessionDep = Annotated[Session, Depends(get_session)]
DatabaseDep = Annotated[Database, Depends(get_database)]
