from __future__ import annotations
from fastapi import APIRouter, Query, HTTPException, status
from typing import List, Optional
import models.movimientos as class_mov
from dependencies.dependencies import DatabaseDep, SessionDep

router_mov = APIRouter()


@router_mov.get("/movimientos/{id}")
def show_movimiento(
    db: DatabaseDep, session: SessionDep, id: int
) -> class_mov.Ext_Movement:
    """Función de la ruta movimiento/{id}:
    Parametros: ID tipo int (verificado por FastAPI).

    Return: Devuelve un objeto de clase movimiento del id correspondiente.
    Si el ID no se encuentra, ERROR 404 advirtiendo esto"""
    movimiento = db.get_extended_movement(session, id)
    if len(movimiento) == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Movimiento not found"
        )
    return db.get_extended_movement(session, id)[0]


@router_mov.get("/movimientos")
def list_movimientos(
    db: DatabaseDep,
    session: SessionDep,
    nombre_parcial: Optional[str] = None,
    tipo: Optional[int] = None,
    offset: int = Query(default=0),
    limit: int = Query(default=25, le=50),
) -> List[class_mov.Movimiento]:
    """Función de la ruta movimiento/{id}:
    Parametros: offset y limit de tipo int (verificado por FastAPI) como queries.

    Return: Devuelve una lista de objetos de clase movimiento simple.
    Los IDs varían acorde al offset y el limit. En caso de offset fuera
    de rango, se devuelve una lista vacía (no se encontraron en la .DB)"""
    if nombre_parcial is None and tipo is None:
        return db.list_movements(session, offset, limit)
    if nombre_parcial is not None and not nombre_parcial.isalpha():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="SOLO caracteres alfabéticos para NOMBRE",
        )

    return db.get_simple_movement(
        session, partial=nombre_parcial, tipo=tipo, limit=limit, offset=offset
    )
