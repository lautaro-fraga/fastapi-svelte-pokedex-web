from sqlmodel import Session, SQLModel, create_engine, func, select
from sqlmodel.pool import StaticPool

from database.seed.csv_loader import (
    construct_database,
    create_move_methods_dictionary,
)
from database.seed.seeder import Seeder
from models import Pokemon


def test_csv_loader_counts_and_methods():
    pokedex, moves = construct_database()
    assert len(pokedex) == 1092
    assert len(moves) > 0
    assert moves[1]["name"] == "Pound"

    methods = create_move_methods_dictionary()
    assert set(methods.keys()) >= {1, 2, 3, 4}
    assert methods[1] == "Level up"


def test_seeder_is_idempotent():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)

    seeder = Seeder(engine=engine)
    seeder.seed_if_needed()
    with Session(engine) as session:
        first_count = session.exec(select(func.count(Pokemon.id))).one()

    seeder.seed_if_needed()
    with Session(engine) as session:
        second_count = session.exec(select(func.count(Pokemon.id))).one()

    assert first_count == 1092
    assert second_count == first_count
