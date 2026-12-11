from __future__ import annotations
from fastapi import APIRouter, Query, HTTPException, status
from schemas.pokemon import PokemonDetail, PokemonSummary
from typing import List, Optional, Union
from core.dependencies import DatabaseDep, SessionDep

router_pok = APIRouter()


@router_pok.get("/pokemon")
def list_pokemon(
    db: DatabaseDep,
    session: SessionDep,
    nombre_parcial: Optional[str] = None,
    tipo: Optional[int] = None,
    offset: int = Query(default=0),
    limit: int = Query(default=25, le=50),
) -> List[PokemonSummary]:
    """Objetivo: listar pokemons acorde a tipo (int) y nombre_parcial, ambos arg. opcionales.
    Los parametros offset y limit son utilizados en el SELECT QUERY, delimitando la cantidad
    de resultados recibidos"""
    if nombre_parcial is None and tipo is None:
        return db.list_pokemons(session, offset=offset, limit=limit)
    return db.flexible_search_pok(
        session, offset=offset, limit=limit, partial=nombre_parcial, type=tipo
    )


@router_pok.get("/pokemon/{id}")
def find_pokemon(db: DatabaseDep, session: SessionDep, id: int) -> Union[PokemonDetail, List]:
    """Devuelve el correspondiente pokemon acorde al id (int) ingresado. Si no
    se encuentra ningún pokemon, se deevuelve un STATUS 404 y un JSON con
    el mensaje adecuado"""
    pokemon = db.search_pok(session, id)
    if pokemon == []:  # len = 0, no pokemons found
        return []
        # raise HTTPException(
        #     status_code=status.HTTP_404_NOT_FOUND, detail="Pokemon not found"
        # )
    return pokemon[0]