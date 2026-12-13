import pytest
from pydantic import ValidationError

from schemas.common import NamedEntity
from schemas.member import MemberUpdate
from schemas.move import MoveResponse
from schemas.pokemon import PokemonDetail, Stats
from schemas.team import TeamCreate, TeamFilters, TeamUpdate


def test_team_create_and_update_validation():
    team = TeamCreate(name="Alpha", generation_id=1)
    assert team.name == "Alpha"
    assert team.generation_id == 1

    updated = TeamUpdate(name="Beta", generation_id=2)
    assert updated.name == "Beta"
    assert updated.generation_id == 2

    with pytest.raises(ValidationError):
        TeamCreate(name="MissingGen")  # type: ignore[call-arg]

    with pytest.raises(ValidationError):
        TeamUpdate(name="BadGen", generation_id="not-an-int")  # type: ignore[arg-type]

    with pytest.raises(ValidationError):
        TeamCreate(name="   ", generation_id=1)


def test_member_update_moves_list_int():
    payload = MemberUpdate(nickname="Bulby", moves=[1, 22])
    assert payload.nickname == "Bulby"
    assert payload.moves == [1, 22]

    with pytest.raises(ValidationError):
        MemberUpdate(nickname="Bulby", moves=["bad"])  # type: ignore[list-item]


def test_stats_serialization_keys():
    stats = Stats(
        attack=49,
        defense=49,
        special_attack=65,
        special_defense=65,
        hp=45,
        speed=45,
    )
    assert stats.model_dump() == {
        "attack": 49,
        "defense": 49,
        "special_attack": 65,
        "special_defense": 65,
        "hp": 45,
        "speed": 45,
    }


def test_move_response_type_union():
    gen = NamedEntity(id=1, name="Generación I")
    with_type = MoveResponse(
        id=1,
        name="Destructor",
        generation=gen,
        type=NamedEntity(id=1, name="Normal"),
        category="físico",
        power=40,
        accuracy=100,
        power_points=35,
        effect="Inflicts regular damage.",
    )
    assert isinstance(with_type.type, NamedEntity)

    not_avail = MoveResponse(
        id=100,
        name="Unknown",
        generation=gen,
        type="NOT AVAILABLE",
        category="estado",
        power=0,
        accuracy=0,
        power_points=10,
        effect="None",
    )
    assert not_avail.type == "NOT AVAILABLE"

    with pytest.raises(ValidationError):
        MoveResponse(
            id=2,
            name="Bad",
            generation=gen,
            type="INVALID",  # type: ignore[arg-type]
            category="estado",
            power=0,
            accuracy=0,
            power_points=10,
            effect="None",
        )


def test_team_filters_bounds():
    defaults = TeamFilters()
    assert defaults.limit == 100
    assert defaults.offset == 0

    with pytest.raises(ValidationError):
        TeamFilters(limit=0)

    with pytest.raises(ValidationError):
        TeamFilters(limit=101)

    with pytest.raises(ValidationError):
        TeamFilters(offset=-1)


def test_pokemon_detail_defaults():
    detail = PokemonDetail(
        id=1,
        name="bulbasaur",
        image="url",
        height=0.7,
        weight=6.9,
        abilities=[],
        generations=[],
        stats=Stats(
            attack=49,
            defense=49,
            special_attack=65,
            special_defense=65,
            hp=45,
            speed=45,
        ),
    )
    assert detail.types == []
    assert detail.evolutions == []
    assert detail.pre_evolutions == []
    assert detail.egg_moves == []
    assert detail.machine_moves == []
    assert detail.level_moves == []
