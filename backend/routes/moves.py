import re
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query, status

from core.dependencies import DatabaseDep, SessionDep
from schemas.move import MoveDetail, MoveResponse

router = APIRouter()


@router.get("/moves/{id}")
def get_move(db: DatabaseDep, session: SessionDep, id: int) -> MoveDetail:
    """Return detailed move information including Pokemon that learn it."""
    moves = db.get_move_detail(session, id)
    if len(moves) == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Move not found"
        )
    return moves[0]


@router.get("/moves")
def list_moves(
    db: DatabaseDep,
    session: SessionDep,
    partial_name: Optional[str] = None,
    type_id: Optional[int] = None,
    offset: int = Query(0, ge=0),
    limit: int = Query(25, ge=1, le=50),
) -> List[MoveResponse]:
    """List moves with optional filtering by partial name and/or type ID."""
    if partial_name is None and type_id is None:
        return db.list_moves(session, offset, limit)
    if partial_name is not None:
        cleaned_name = partial_name.strip()
        if not re.fullmatch(r"[^\W_]+(?:[ '.\-]+[^\W_]+)*", cleaned_name):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="partial_name must contain only letters",
            )
        partial_name = cleaned_name

    return db.query_moves(
        session,
        partial_name=partial_name,
        type_id=type_id,
        limit=limit,
        offset=offset,
    )
