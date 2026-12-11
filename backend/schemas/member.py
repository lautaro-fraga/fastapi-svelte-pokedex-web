from pydantic import BaseModel

from schemas.move import MoveResponse
from schemas.pokemon import PokemonSummary, PokemonWithStats


class MemberBase(BaseModel):
    id: int
    apodo: str
    movimientos: list[MoveResponse]


class MemberResponse(MemberBase):
    pokemon: PokemonSummary


class MemberWithStats(MemberBase):
    pokemon: PokemonWithStats


class MemberCreate(BaseModel):
    id_pokemon: int
    apodo: str


class MemberUpdate(BaseModel):
    apodo: str
    movimientos: list[int]


class MemberMoveCreate(BaseModel):
    id_movimiento: int
