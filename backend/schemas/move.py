from typing import Literal, Union

from pydantic import ConfigDict

from schemas.common import NamedEntity


class MoveResponse(NamedEntity):
    model_config = ConfigDict(extra="ignore")

    generaciones: NamedEntity
    tipos: Union[NamedEntity, Literal["NO DISPONIBLE"]]
    categoria: str
    potencia: int
    precision: int
    puntos_de_poder: int
    efecto: str


from schemas.pokemon import PokemonForMove  # noqa: E402


class MoveDetail(MoveResponse):
    pokemon_por_nivel: list[PokemonForMove] = []
    pokemon_por_maquina: list[PokemonForMove] = []
    pokemon_por_huevo: list[PokemonForMove] = []
