import pytest
from fastapi import HTTPException
from sqlmodel import Session

from database import Database


@pytest.fixture
def db():
    return Database()


def test_list_pokemon_builds_simple_pokemon(seeded_session: Session, db: Database):
    results = db.list_pokemon(seeded_session, offset=0, limit=5)
    assert len(results) == 5
    bulba = results[0]
    assert bulba.id == 1
    assert bulba.name == "bulbasaur"
    assert len(bulba.types) == 2
    assert len(bulba.generations) >= 1


def test_get_pokemon_detail_evolutions_weaknesses_and_moves(
    seeded_session: Session, db: Database
):
    # Ivysaur (id=2) has pre_evolution bulbasaur and evolution venusaur
    ivy_list = db.get_pokemon(seeded_session, 2)
    assert len(ivy_list) == 1
    ivy = ivy_list[0]
    assert ivy.name == "ivysaur"
    assert any(t.weaknesses for t in ivy.types)
    assert any(p.name == "bulbasaur" for p in ivy.pre_evolutions)
    assert any(e.name == "venusaur" for e in ivy.evolutions)
    # F7 regression: machine_moves must be populated by method ID
    assert len(ivy.machine_moves) > 0
    assert len(ivy.level_moves) > 0
    bulba = db.get_pokemon(seeded_session, 1)[0]
    assert len(bulba.egg_moves) > 0


def test_search_pokemon_filters_and_validation(seeded_session: Session, db: Database):
    by_name = db.search_pokemon(
        seeded_session, offset=0, limit=10, partial_name="bulba", type_id=None
    )
    assert [p.name for p in by_name] == ["bulbasaur"]

    by_type = db.search_pokemon(
        seeded_session, offset=0, limit=5, partial_name=None, type_id=12
    )
    assert len(by_type) == 5
    assert all(any(t.id == 12 for t in p.types) for p in by_type)

    by_both = db.search_pokemon(
        seeded_session, offset=0, limit=10, partial_name="saur", type_id=4
    )
    assert any(p.name == "bulbasaur" for p in by_both)

    none_found = db.search_pokemon(
        seeded_session, offset=0, limit=10, partial_name="zzzzzzzz", type_id=None
    )
    assert none_found == []

    porygon2 = db.search_pokemon(
        seeded_session, offset=0, limit=10, partial_name="porygon2", type_id=None
    )
    assert [p.name for p in porygon2] == ["porygon2"]

    ho_oh = db.search_pokemon(
        seeded_session, offset=0, limit=10, partial_name="ho-oh", type_id=None
    )
    assert [p.name for p in ho_oh] == ["ho-oh"]

    with pytest.raises(HTTPException) as exc_info:
        db.search_pokemon(
            seeded_session, offset=0, limit=10, partial_name="bulba%", type_id=None
        )
    assert exc_info.value.status_code == 400


def test_get_pokemon_unknown_id_returns_empty_list(
    seeded_session: Session, db: Database
):
    assert db.get_pokemon(seeded_session, 999999) == []
