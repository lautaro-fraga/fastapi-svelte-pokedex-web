import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from database.seed.seeder import Seeder

from models import (
    Generation,
    Method,
    Move,
    MoveGeneration,
    MoveType,
    Pokemon,
    PokemonGeneration,
    PokemonMoveMethod,
    PokemonType,
    Type,
)


@pytest.fixture
def engine():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)
    return engine


@pytest.fixture
def session(engine):
    with Session(engine) as session:
        session.add(Generation(id=1, name="Generacion I"))
        session.add(Type(id=12, name="Planta"))
        session.add(Type(id=4, name="Veneno"))
        session.add(Method(id=1, name="Nivel"))
        venusaur = Pokemon(
            id=3,
            name="venusaur",
            image="url",
            height=2,
            weight=70,
            attack=60,
            defense=60,
            special_attack=80,
            special_defense=80,
            speed=60,
            hp=50,
        )
        session.add(venusaur)
        for move_id, move_name in [
            (230, "Dulce Aroma"),
            (72, "Mega Drenado"),
            (22, "Látigo Cepa"),
            (71, "Absorber"),
            (79, "Somnífero"),
        ]:
            session.add(
                Move(
                    id=move_id,
                    name=move_name,
                    category="especial",
                    power=0,
                    accuracy=100,
                    power_points=20,
                    effect="Efecto",
                )
            )
            session.add(MoveGeneration(move_id=move_id, generation_id=1))
            session.add(MoveType(move_id=move_id, type_id=12))
            session.add(
                PokemonMoveMethod(move_id=move_id, method_id=1, pokemon_id=3)
            )
        session.add(PokemonGeneration(pokemon_id=3, generation_id=1))
        session.add(PokemonType(type_id=12, pokemon_id=3))
        session.add(PokemonType(type_id=4, pokemon_id=3))
        session.commit()
        yield session


@pytest.fixture(scope="session")
def seeded_engine():
    """Session-scoped in-memory SQLite engine seeded from CSVs."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    Seeder(engine=engine).seed_if_needed()
    return engine


@pytest.fixture()
def seeded_session(seeded_engine):
    """Function-scoped SQLModel session bound to the seeded in-memory engine."""
    with Session(seeded_engine) as session:
        yield session
