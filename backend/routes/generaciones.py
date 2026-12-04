from __future__ import annotations
from fastapi import APIRouter
import models.general as models
from typing import List
from dependencies.dependencies import DatabaseDep, SessionDep

router_generación = APIRouter()


@router_generación.get("/generaciones")
def list_generaciones(session: SessionDep, db: DatabaseDep) -> List[models.Generacion]:
    """Lista las generaciones de Pokemons disponibles en la .db"""
    return db.list_generaciones(session)
