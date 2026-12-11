from typing import Literal, Union

from pydantic import ConfigDict

from schemas.common import NamedEntity


class MoveResponse(NamedEntity):
    model_config = ConfigDict(extra="ignore")

    generation: NamedEntity
    type: Union[NamedEntity, Literal["NOT AVAILABLE"]]
    category: str
    power: int
    accuracy: int
    power_points: int
    effect: str


from schemas.pokemon import PokemonForMove  # noqa: E402


class MoveDetail(MoveResponse):
    level_pokemon: list[PokemonForMove] = []
    machine_pokemon: list[PokemonForMove] = []
    egg_pokemon: list[PokemonForMove] = []
