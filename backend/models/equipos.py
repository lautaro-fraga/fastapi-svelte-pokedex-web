from pydantic import BaseModel
from models.general import basico
from models.pokemones import PokemonConStats
from models.movimientos import Movimiento
from models.integrantes import Integrante, IntegranteConStats


class PokemonEquipo(BaseModel):
    id: int
    apodo: str
    pokemon: PokemonConStats
    movimientos: list[Movimiento] | None = []


class Equipo(basico):
    generacion: basico
    integrantes: list[Integrante] | None = []


class EquipoConStats(BaseModel):
    id: int
    nombre: str
    generacion: basico
    integrantes: list[IntegranteConStats]


class EquipoUpsert(BaseModel):
    nombre: str
    id_generacion: int


class EquipoShow(basico):
    generacion: basico
    cant_integrantes: int


class Error(BaseModel):
    detail: str
