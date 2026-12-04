from fastapi import APIRouter, status
from dependencies.dependencies import DatabaseDep, SessionDep
from models.integrantes import (
    Integrante,
    IntegranteUpsert,
    MovimientoInput,
    IntegranteUpdateInput,
)
from models.movimientos import Movimiento
from models.equipos import Error

router_int = APIRouter()


@router_int.post("/", status_code=status.HTTP_201_CREATED)
def agregar_integrante(
    session: SessionDep,
    db: DatabaseDep,
    id_equipo: int,
    integrante_nuevo: IntegranteUpsert,
):
    return db.agregar_integrante(session, id_equipo, integrante_nuevo)


@router_int.post("/{id_integrante}/movimientos", status_code=status.HTTP_201_CREATED)
def agregar_movimiento(
    session: SessionDep,
    db: DatabaseDep,
    id_equipo: int,
    id_integrante: int,
    movimiento_input: MovimientoInput,
):
    return db.agregar_movimiento_a_integrante(
        session, id_equipo, id_integrante, movimiento_input
    )


@router_int.put(
    "/{id_integrante}/",
    responses={status.HTTP_404_NOT_FOUND: {"model": Error}},
)
def editar_integrante(
    session: SessionDep,
    db: DatabaseDep,
    id_equipo: int,
    id_integrante: int,
    integrante_actualizado: IntegranteUpdateInput,
) -> Integrante:
    return db.editar_integrante_equipo(session, id_equipo, id_integrante, integrante_actualizado)


@router_int.delete(
    "/{id_integrante}/",
    responses={status.HTTP_404_NOT_FOUND: {"model": Error}},
)
def eliminar_integrante(
    session: SessionDep,
    db: DatabaseDep,
    id_equipo: int,
    id_integrante: int,
) -> Integrante:
    return db.eliminar_integrante_equipo(session, id_equipo, id_integrante)
