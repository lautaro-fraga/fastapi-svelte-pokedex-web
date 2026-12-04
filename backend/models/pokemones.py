from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional, List

from models.general import basico, Tipos
from models.movimientos import Movimiento, Pokemon_for_movements

# from fastapi import FastAPI


class Statistics(BaseModel):
    Ataque: int
    Defensa: int
    Ataque_Especial: int
    Defensa_Especial: int
    HP: int = Field(alias="HP")
    Velocidad: int

    class Config:
        alias_generator = str.lower
        allow_population_by_alias = True
        populate_by_name = True


class Evolution(basico):
    imagen: str

    class Config:
        extra = "allow"  # Allow extra fields


class Simple_Pokemon(BaseModel):
    id: int
    nombre: str
    imagen: str
    tipos: List[basico]
    generaciones: List[basico] = []

    class Config:
        extra = "ignore"  # Ignore extra fields


class Pokemon(Simple_Pokemon, Pokemon_for_movements):
    tipos: List[Tipos] = []
    habilidades: List[basico]
    estadisticas: Statistics
    evoluciones: List[Evolution] = []
    involuciones: List[Evolution] = []
    movimientos_huevo: Optional[List[Movimiento]] = []
    movimientos_maquina: Optional[List[Movimiento]] = []
    movimientos_nivel: Optional[List[Movimiento]] = []


class PokemonConStats(Simple_Pokemon):
    estadisticas: Statistics
