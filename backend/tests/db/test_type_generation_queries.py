import pytest
from fastapi import HTTPException
from sqlmodel import Session

from database import Database


@pytest.fixture
def db():
    return Database()


def test_list_types_includes_weaknesses(seeded_session: Session, db: Database):
    types = db.list_types(seeded_session)
    assert len(types) > 0
    grass = next(t for t in types if t.id == 12)
    assert grass.name == "Planta"
    assert len(grass.weaknesses) > 0


def test_list_generations_ordered(seeded_session: Session, db: Database):
    gens = db.list_generations(seeded_session)
    assert len(gens) >= 8
    ids = [g.id for g in gens]
    assert ids == sorted(ids)


def test_get_generation_404(seeded_session: Session, db: Database):
    with pytest.raises(HTTPException) as exc_info:
        db.get_generation(seeded_session, 9999)
    assert exc_info.value.status_code == 404
