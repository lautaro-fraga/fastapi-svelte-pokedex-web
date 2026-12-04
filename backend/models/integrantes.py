from pydantic import BaseModel
from models.pokemones import Simple_Pokemon, PokemonConStats
from models.movimientos import Movimiento


class Integrante(BaseModel):
    id: int
    apodo: str
    pokemon: Simple_Pokemon
    movimientos: list[Movimiento]


class IntegranteConStats(BaseModel):
    id: int
    apodo: str
    pokemon: PokemonConStats
    movimientos: list[Movimiento]


class IntegranteUpsert(BaseModel):
    id_pokemon: int
    apodo: str


class MovimientoInput(BaseModel):
    id_movimiento: int


class IntegranteUpdateInput(BaseModel):
    apodo: str
    movimientos: list[int]
