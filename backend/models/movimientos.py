from __future__ import annotations
from models.general import basico
from typing import Union
from typing_extensions import Literal
from pydantic import BaseModel

# from fastapi import FastAPI


class Movimiento(basico):
    generaciones: basico
    tipos: Union[basico, Literal["NO DISPONIBLE"]]
    categoria: str
    potencia: int
    precision: int
    puntos_de_poder: int
    efecto: str

    class Config:
        extra = "ignore"  # Allow and ignore extra fields


class Ext_Movement(Movimiento):
    pokemon_por_nivel: list[Pokemon_for_movements] = []
    pokemon_por_maquina: list[Pokemon_for_movements] = []
    pokemon_por_huevo: list[Pokemon_for_movements] = []


class list_movimiento(BaseModel):
    movimientos: list[Movimiento] = []


class Pokemon_for_movements(BaseModel):
    id: int
    nombre: str
    imagen: str
    altura: float
    peso: float

    class Config:
        extra = "ignore"  # Ignore extra fields
