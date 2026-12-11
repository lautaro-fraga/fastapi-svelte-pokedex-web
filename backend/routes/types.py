from fastapi import APIRouter

from core.dependencies import DatabaseDep, SessionDep
from schemas.common import TypeWithWeaknesses

router = APIRouter()


@router.get("/")
def list_types(db: DatabaseDep, session: SessionDep) -> list[TypeWithWeaknesses]:
    """List all Pokemon types along with their weaknesses."""
    return db.list_types(session)
