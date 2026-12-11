from typing import Generator, Optional

from sqlalchemy import Engine
from sqlmodel import SQLModel, Session, create_engine

from core.config import settings
import models  # noqa: F401  # register all ORM tables with SQLModel.metadata

_engine: Optional[Engine] = None


def create_db_engine() -> Engine:
    return create_engine(
        f"sqlite:///{settings.sqlite_file_path}",
        echo=settings.db_echo,
    )


def get_engine() -> Optional[Engine]:
    return _engine


def init_db(reset: bool = False) -> Engine:
    """Initialize the SQLite engine and create tables if needed.

    When reset is True, all tables are dropped and recreated.
    """
    global _engine
    _engine = create_db_engine()
    if reset:
        SQLModel.metadata.drop_all(_engine)
        SQLModel.metadata.create_all(_engine)
    elif not settings.sqlite_file_path.exists():
        SQLModel.metadata.create_all(_engine)
    return _engine


def get_session() -> Generator[Session, None, None]:
    with Session(_engine) as session:
        yield session
