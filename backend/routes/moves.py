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
    offset: int = Query(default=0),
    limit: int = Query(default=25, le=50),
) -> List[MoveResponse]:
    """List moves with optional filtering by partial name and/or type ID."""
    if partial_name is None and type_id is None:
        return db.list_moves(session, offset, limit)
    if partial_name is not None and not partial_name.isalpha():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="partial_name must contain only letters",
        )

    return db.query_moves(
        session,
        partial_name=partial_name,
        type_id=type_id,
        limit=limit,
        offset=offset,
    )
