import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from sqlmodel import SQLModel, Session, create_engine
from sqlmodel.pool import StaticPool
from models import (
    Generation,
    Type,
    Pokemon,
    Movement,
    Method,
    PokemonGeneration as Generation_Pokemon,
    PokemonType as Type_Pokemon,
    MoveGeneration as Movements_Generation,
    MoveType as Movements_Types,
    PokemonMoveMethod as Movements_Method_Pokemon,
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
        session.add(Generation(id=1, nombre="Generacion I"))
        session.add(Type(id=12, nombre="Planta"))
        session.add(Type(id=4, nombre="Veneno"))
        session.add(Method(id=1, nombre="Nivel"))
        venusaur = Pokemon(
            id=3,
            nombre="venusaur",
            imagen="url",
            altura=2,
            peso=70,
            Ataque=60,
            Defensa=60,
            Ataque_Especial=80,
            Defensa_Especial=80,
            Velocidad=60,
            HP=50,
        )
        session.add(venusaur)
        session.add(
            Movement(
                id=230,
                nombre="Dulce Aroma",
                categoria="especial",
                potencia=0,
                precision=100,
                puntos_de_poder=20,
                efecto="Efecto",
            )
        )
        session.add(
            Movement(
                id=72,
                nombre="Mega Drenado",
                categoria="especial",
                potencia=0,
                precision=100,
                puntos_de_poder=20,
                efecto="Efecto",
            )
        )
        session.add(
            Movement(
                id=22,
                nombre="Látigo Cepa",
                categoria="especial",
                potencia=0,
                precision=100,
                puntos_de_poder=20,
                efecto="Efecto",
            )
        )
        session.add(
            Movement(
                id=71,
                nombre="Absorber",
                categoria="especial",
                potencia=0,
                precision=100,
                puntos_de_poder=20,
                efecto="Efecto",
            )
        )
        session.add(
            Movement(
                id=79,
                nombre="Somnífero",
                categoria="especial",
                potencia=0,
                precision=100,
                puntos_de_poder=20,
                efecto="Efecto",
            )
        )
        session.add(Movements_Generation(movement_id=230, generation_id=1))
        session.add(Movements_Generation(movement_id=79, generation_id=1))
        session.add(Movements_Generation(movement_id=71, generation_id=1))
        session.add(Movements_Generation(movement_id=72, generation_id=1))
        session.add(Movements_Generation(movement_id=22, generation_id=1))
        session.add(Movements_Types(movement_id=230, type_id=12))
        session.add(Movements_Types(movement_id=79, type_id=12))
        session.add(Movements_Types(movement_id=71, type_id=12))
        session.add(Movements_Types(movement_id=22, type_id=12))
        session.add(Movements_Types(movement_id=72, type_id=12))
        session.add(
            Movements_Method_Pokemon(movement_id=230, method_id=1, pokemon_id=3)
        )
        session.add(Movements_Method_Pokemon(movement_id=79, method_id=1, pokemon_id=3))
        session.add(Movements_Method_Pokemon(movement_id=71, method_id=1, pokemon_id=3))
        session.add(Movements_Method_Pokemon(movement_id=22, method_id=1, pokemon_id=3))
        session.add(Movements_Method_Pokemon(movement_id=72, method_id=1, pokemon_id=3))
        session.add(Generation_Pokemon(pokemon_id=3, generation_id=1))
        session.add(Type_Pokemon(type_id=12, pokemon_id=3))
        session.add(Type_Pokemon(type_id=4, pokemon_id=3))
        session.commit()
        yield session
