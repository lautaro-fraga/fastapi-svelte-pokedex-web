from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query, status

from core.dependencies import DatabaseDep, SessionDep
from schemas.common import ErrorResponse
from schemas.pokemon import PokemonDetail, PokemonSummary

router = APIRouter()


@router.get(
    "/pokemon",
    responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}},
)
def list_pokemon(
    db: DatabaseDep,
    session: SessionDep,
    partial_name: Optional[str] = None,
    type_id: Optional[int] = None,
    offset: int = Query(0, ge=0),
    limit: int = Query(25, ge=1, le=50),
) -> List[PokemonSummary]:
    """List Pokemon optionally filtered by partial name and/or type ID."""
    if partial_name is None and type_id is None:
        return db.list_pokemon(session, offset=offset, limit=limit)
    results = db.search_pokemon(
        session,
        offset=offset,
        limit=limit,
        partial_name=partial_name,
        type_id=type_id,
    )
    if not results:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Pokemon not found"
        )
    return results


@router.get(
    "/pokemon/{id}",
    responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}},
)
def get_pokemon(
    db: DatabaseDep, session: SessionDep, id: int
) -> PokemonDetail:
    """Return full details for the Pokemon with the given ID, or 404 if not found."""
    pokemon = db.get_pokemon(session, id)
    if not pokemon:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Pokemon not found"
        )
    return pokemon[0]
