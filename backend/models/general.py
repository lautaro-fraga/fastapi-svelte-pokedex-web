from __future__ import annotations
from pydantic import BaseModel


class basico(BaseModel):
    id: int
    nombre: str


class Tipos(basico):
    debilidades: list[basico]


class Generacion(basico):
    pass
