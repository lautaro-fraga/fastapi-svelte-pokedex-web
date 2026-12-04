from typing import Annotated
from fastapi import APIRouter, Query, status

from models.equipos import Equipo, EquipoShow, EquipoConStats, EquipoUpsert, Error
from dependencies.dependencies import DatabaseDep, SessionDep
from models.sqlmodel import FiltrosEquipo

router_equipo = APIRouter()


@router_equipo.get("/equipos/")
def list(
    session: SessionDep, db: DatabaseDep, filtros: Annotated[FiltrosEquipo, Query()]
) -> list[EquipoShow]:
    return db.list_equipos(session, filtros)


@router_equipo.get(
    "/equipos/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}}
)
def show(session: SessionDep, db: DatabaseDep, id: int) -> EquipoConStats:
    return db.show_equipo(session, id)


@router_equipo.post("/equipos/", status_code=status.HTTP_201_CREATED)
def create(
    session: SessionDep, db: DatabaseDep, equipo_a_crear: EquipoUpsert
) -> EquipoConStats:
    equipo = db.add_equipo(session, equipo_a_crear)
    return equipo


@router_equipo.put(
    "/equipos/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}}
)
def update(
    session: SessionDep, db: DatabaseDep, id: int, equipo_actualizado: EquipoUpsert
) -> Equipo:
    equipo = db.update_equipo(session, id, equipo_actualizado)
    return equipo


@router_equipo.delete(
    "/equipos/{id}", responses={status.HTTP_404_NOT_FOUND: {"model": Error}}
)
def delete(session: SessionDep, db: DatabaseDep, id: int) -> EquipoConStats:
    equipo = db.delete_equipo(session, id)
    return equipo
