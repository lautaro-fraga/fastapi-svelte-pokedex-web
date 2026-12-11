from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from schemas.common import NamedEntity, TypeWithWeaknesses


class Stats(BaseModel):
    model_config = ConfigDict(alias_generator=str.lower, populate_by_name=True)

    Ataque: int
    Defensa: int
    Ataque_Especial: int
    Defensa_Especial: int
    HP: int = Field(alias="HP")
    Velocidad: int


class PokemonBase(NamedEntity):
    imagen: str


class PokemonEvolution(PokemonBase):
    model_config = ConfigDict(extra="allow")


class PokemonSummary(PokemonBase):
    model_config = ConfigDict(extra="ignore")

    tipos: List[NamedEntity]
    generaciones: List[NamedEntity] = []


class PokemonWithStats(PokemonSummary):
    estadisticas: Stats


class PokemonForMove(PokemonBase):
    model_config = ConfigDict(extra="ignore")

    altura: float
    peso: float


from schemas.move import MoveResponse  # noqa: E402


class PokemonDetail(PokemonWithStats, PokemonForMove):
    tipos: List[TypeWithWeaknesses] = []
    habilidades: List[NamedEntity]
    evoluciones: List[PokemonEvolution] = []
    involuciones: List[PokemonEvolution] = []
    movimientos_huevo: Optional[List[MoveResponse]] = []
    movimientos_maquina: Optional[List[MoveResponse]] = []
    movimientos_nivel: Optional[List[MoveResponse]] = []
