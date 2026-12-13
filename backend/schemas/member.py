from typing import Optional

from pydantic import BaseModel

from schemas.move import MoveResponse
from schemas.pokemon import PokemonSummary, PokemonWithStats


class MemberBase(BaseModel):
    id: int
    nickname: str
    moves: list[MoveResponse]


class MemberResponse(MemberBase):
    pokemon: PokemonSummary


class MemberWithStats(MemberBase):
    pokemon: PokemonWithStats


class MemberCreate(BaseModel):
    pokemon_id: int
    nickname: str


class MemberUpdate(BaseModel):
    nickname: Optional[str] = None
    moves: Optional[list[int]] = None


class MemberMoveCreate(BaseModel):
    move_id: int
