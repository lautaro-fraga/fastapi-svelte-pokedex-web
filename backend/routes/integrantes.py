from fastapi import APIRouter, status
from core.dependencies import DatabaseDep, SessionDep
from schemas.common import ErrorResponse
from schemas.member import (
    MemberCreate,
    MemberMoveCreate,
    MemberResponse,
    MemberUpdate,
)

router_int = APIRouter()


@router_int.post("/", status_code=status.HTTP_201_CREATED)
def agregar_integrante(
    session: SessionDep,
    db: DatabaseDep,
    id_equipo: int,
    integrante_nuevo: MemberCreate,
):
    return db.agregar_integrante(session, id_equipo, integrante_nuevo)


@router_int.post("/{id_integrante}/movimientos", status_code=status.HTTP_201_CREATED)
def agregar_movimiento(
    session: SessionDep,
    db: DatabaseDep,
    id_equipo: int,
    id_integrante: int,
    movimiento_input: MemberMoveCreate,
):
    return db.agregar_movimiento_a_integrante(
        session, id_equipo, id_integrante, movimiento_input
    )


@router_int.put(
    "/{id_integrante}/",
    responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}},
)
def editar_integrante(
    session: SessionDep,
    db: DatabaseDep,
    id_equipo: int,
    id_integrante: int,
    integrante_actualizado: MemberUpdate,
) -> MemberResponse:
    return db.editar_integrante_equipo(session, id_equipo, id_integrante, integrante_actualizado)


@router_int.delete(
    "/{id_integrante}/",
    responses={status.HTTP_404_NOT_FOUND: {"model": ErrorResponse}},
)
def eliminar_integrante(
    session: SessionDep,
    db: DatabaseDep,
    id_equipo: int,
    id_integrante: int,
) -> MemberResponse:
    return db.eliminar_integrante_equipo(session, id_equipo, id_integrante)
