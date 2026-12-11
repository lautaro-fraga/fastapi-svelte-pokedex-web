from typing import Annotated
from fastapi import APIRouter, Query, status

from schemas.common import ErrorResponse
from schemas.team import (
    TeamCreate,
    TeamDetail,
    TeamFilters,
    TeamResponse,
    TeamSummary,
    TeamUpdate,
)
from core.dependencies import DatabaseDep, SessionDep

router_equipo = APIRouter()


@router_equipo.get("/equipos/")
def list(
    session: SessionDep, db: DatabaseDep, filtros: Annotated[TeamFilters, Query()]
) -> list[TeamSummary]:
    return db.list_equipos(session, filtros)


@router_equipo.get(
    "/equipos/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}}
)
def show(session: SessionDep, db: DatabaseDep, id: int) -> TeamDetail:
    return db.show_equipo(session, id)


@router_equipo.post("/equipos/", status_code=status.HTTP_201_CREATED)
def create(
    session: SessionDep, db: DatabaseDep, equipo_a_crear: TeamCreate
) -> TeamDetail:
    equipo = db.add_equipo(session, equipo_a_crear)
    return equipo


@router_equipo.put(
    "/equipos/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}}
)
def update(
    session: SessionDep, db: DatabaseDep, id: int, equipo_actualizado: TeamUpdate
) -> TeamResponse:
    equipo = db.update_equipo(session, id, equipo_actualizado)
    return equipo


@router_equipo.delete(
    "/equipos/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}}
)
def delete(session: SessionDep, db: DatabaseDep, id: int) -> TeamDetail:
    equipo = db.delete_equipo(session, id)
    return equipo
