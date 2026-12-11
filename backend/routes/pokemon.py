from typing import List, Optional, Union

from fastapi import APIRouter, Query

from core.dependencies import DatabaseDep, SessionDep
from schemas.pokemon import PokemonDetail, PokemonSummary

router = APIRouter()


@router.get("/pokemon")
def list_pokemon(
    db: DatabaseDep,
    session: SessionDep,
    partial_name: Optional[str] = None,
    type_id: Optional[int] = None,
    offset: int = Query(default=0),
    limit: int = Query(default=25, le=50),
) -> List[PokemonSummary]:
    """List Pokemon optionally filtered by partial name and/or type ID."""
    if partial_name is None and type_id is None:
        return db.list_pokemon(session, offset=offset, limit=limit)
    return db.search_pokemon(
        session,
        offset=offset,
        limit=limit,
        partial_name=partial_name,
        type_id=type_id,
    )


@router.get("/pokemon/{id}")
def get_pokemon(
    db: DatabaseDep, session: SessionDep, id: int
) -> Union[PokemonDetail, List]:
    """Return full details for the Pokemon with the given ID, or [] if not found."""
    pokemon = db.get_pokemon(session, id)
    if pokemon == []:
        return []
    return pokemon[0]
