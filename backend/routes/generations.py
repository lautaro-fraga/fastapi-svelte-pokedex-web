from typing import List

from fastapi import APIRouter

from core.dependencies import DatabaseDep, SessionDep
from schemas.common import GenerationResponse

router = APIRouter()


@router.get("/generations")
def list_generations(
    session: SessionDep, db: DatabaseDep
) -> List[GenerationResponse]:
    """List all available Pokemon generations."""
    return db.list_generations(session)
