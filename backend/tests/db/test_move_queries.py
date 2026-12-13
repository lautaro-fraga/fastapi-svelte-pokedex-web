import pytest
from sqlmodel import Session

from database import Database
from models import MoveType


@pytest.fixture
def db():
    return Database()


def test_query_moves_pagination_and_filters(seeded_session: Session, db: Database):
    out_of_range = db.list_moves(seeded_session, offset=100000, limit=25)
    assert out_of_range == []

    by_type = db.query_moves(seeded_session, offset=0, limit=5, type_id=12)
    assert len(by_type) == 5
    assert all(m.type.id == 12 for m in by_type)

    by_name = db.query_moves(seeded_session, offset=0, limit=10, partial_name="Dulce")
    assert any(m.id == 230 for m in by_name)

    by_ids = db.query_moves(seeded_session, offset=0, limit=10, move_ids=(1, 22))
    assert {m.id for m in by_ids} == {1, 22}


def test_get_move_detail_groups_pokemon_by_method(
    seeded_session: Session, db: Database
):
    details = db.get_move_detail(seeded_session, 230)
    assert len(details) == 1
    move = details[0]
    assert move.name == "Dulce Aroma"
    assert len(move.machine_pokemon) > 0
    assert len(move.level_pokemon) > 0

    light_screen = db.get_move_detail(seeded_session, 113)
    assert len(light_screen) == 1
    assert len(light_screen[0].egg_pokemon) > 0


def test_get_move_detail_without_learners_returns_empty_lists(
    seeded_session: Session, db: Database
):
    # B06: Forcejeo (165) has no PokemonMoveMethod rows
    details = db.get_move_detail(seeded_session, 165)
    assert len(details) == 1
    move = details[0]
    assert move.id == 165
    assert move.level_pokemon == []
    assert move.machine_pokemon == []
    assert move.egg_pokemon == []


def test_move_type_foreign_key_targets_type_id():
    fks = {fk.target_fullname for fk in MoveType.__table__.foreign_keys}
    assert "type.id" in fks
