from __future__ import annotations
from fastapi import APIRouter
from schemas.common import GenerationResponse
from typing import List
from core.dependencies import DatabaseDep, SessionDep

router_generación = APIRouter()


@router_generación.get("/generaciones")
def list_generaciones(session: SessionDep, db: DatabaseDep) -> List[GenerationResponse]:
    """Lista las generaciones de Pokemons disponibles en la .db"""
    return db.list_generaciones(session)
