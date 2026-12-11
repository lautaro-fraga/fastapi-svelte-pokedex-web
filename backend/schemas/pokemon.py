from typing import List, Optional

from pydantic import BaseModel, ConfigDict

from schemas.common import NamedEntity, TypeWithWeaknesses


class Stats(BaseModel):
    attack: int
    defense: int
    special_attack: int
    special_defense: int
    hp: int
    speed: int


class PokemonBase(NamedEntity):
    image: str


class PokemonEvolution(PokemonBase):
    model_config = ConfigDict(extra="allow")


class PokemonSummary(PokemonBase):
    model_config = ConfigDict(extra="ignore")

    types: List[NamedEntity]
    generations: List[NamedEntity] = []


class PokemonWithStats(PokemonSummary):
    stats: Stats


class PokemonForMove(PokemonBase):
    model_config = ConfigDict(extra="ignore")

    height: float
    weight: float


from schemas.move import MoveResponse  # noqa: E402


class PokemonDetail(PokemonWithStats, PokemonForMove):
    types: List[TypeWithWeaknesses] = []
    abilities: List[NamedEntity]
    evolutions: List[PokemonEvolution] = []
    pre_evolutions: List[PokemonEvolution] = []
    egg_moves: Optional[List[MoveResponse]] = []
    machine_moves: Optional[List[MoveResponse]] = []
    level_moves: Optional[List[MoveResponse]] = []
