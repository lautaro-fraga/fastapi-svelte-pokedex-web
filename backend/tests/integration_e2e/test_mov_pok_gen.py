import sys
import os
from fastapi import testclient
from sqlmodel import Session, create_engine, SQLModel, pool
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SQLITE_FILE_PATH = os.path.join(ROOT, "database.db")
sys.path.insert(0, ROOT)

from core.dependencies import get_DAL, get_session
from database import Database
from database.seed.seeder import SeedDB
from main import app
from models import (
    Pokemon,
    PokemonEvolution as Pokemon_Evolution,
    PokemonType as Type_Pokemon,
    PokemonAbility as Ability_Pokemon,
    PokemonGeneration as Generation_Pokemon,
    PokemonMoveMethod as Movements_Method_Pokemon,
    Movement,
    MoveGeneration as Movements_Generation,
    MoveType as Movements_Types,
    Type,
    TypeWeakness as Type_Weakness,
    Ability,
    Generation,
    Method,
    MemberMovement as Member_Movement,
    Team,
    Member,
)
from schemas.team import TeamFilters as FiltrosEquipo


@pytest.fixture(scope="session")
def engine():
    """CREA UNA DB TEMPORAL (EN MEMORIA) QUE SOLO SE HACE SEED UNA VEZ (SCOPE)"""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=pool.StaticPool,
    )
    SQLModel.metadata.create_all(engine)

    seeder = SeedDB(engine=engine)
    seeder.is_db_seeded()

    return engine


@pytest.fixture()
def client(engine):
    __database_instance = Database()

    def get_mockdatabase() -> Database:
        return __database_instance

    def override_get_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_DAL] = get_mockdatabase
    app.dependency_overrides[get_session] = override_get_session

    yield testclient.TestClient(app)


"""TESTS DE INTEGRACIÓN DE ROUTES Y FUNCIONAMIENTO DE LA CLASE DATABASE SOBRE ARCHIVO .DB"""


# ------------------------------   show_movimiento   ------------------------------ #
def test_show_movimiento_MATCH(client):
    response = client.get("/movimientos/230")
    assert response.status_code == 200
    assert response.json()["pokemon_por_maquina"][0]["nombre"] == "bulbasaur"
    assert response.json()["nombre"] == "Dulce Aroma"

    response = client.get("/movimientos/113")
    assert response.status_code == 200
    assert response.json()["pokemon_por_huevo"][0]["nombre"] == "bulbasaur"
    assert response.json()["nombre"] == "Pantalla de Luz"


def test_show_movimiento_NOTMATCH(client):
    response = client.get("/movimientos/1233")
    assert response.status_code == 404
    assert response.json()["detail"] == "Movimiento not found"
    # ... entered {id} is ...


def test_show_movimiento_INVALIDINPUT(client):
    response = client.get("/movimientos/1233a")
    assert response.status_code == 422  # Unproccesable Entity


# ------------------------------   list_movimientos   ------------------------------ #
def test_list_movimientos(client):
    response = client.get("/movimientos?offset=0&limit=25")
    assert response.status_code == 200
    assert response.json()[0]["nombre"] == "Destructor"
    assert (
        response.json()[0]["efecto"]
        == "Inflicts regular damage with no additional effect."
    )
    response = client.get("/movimientos?offset=843&limit=25")
    assert response.status_code == 200
    assert response.json()[0]["nombre"] == "Cielo Oscuro"
    assert (
        response.json()[0]["efecto"]
        == "Changes the weather to Shadow Sky for five turns."
    )

    response = client.get("/movimientos?offset=10000&limit=25")
    assert response.status_code == 200
    assert response.json() == []


# ------------------------------   List_pokemon   ------------------------------ #
def test_list_pokemon(client):
    response = client.get("/pokemon?offset=0&limit=25")
    assert response.status_code == 200
    assert len(response.json()) == 25
    assert response.json()[0]["nombre"] == "bulbasaur"
    assert response.json()[0]["tipos"][0]["nombre"] == "Veneno"
    assert response.json()[0]["generaciones"][2]["nombre"] == "Generación III"

    assert response.json()[24]["nombre"] == "pikachu"
    assert response.json()[24]["tipos"][0]["nombre"] == "Eléctrico"
    assert response.json()[24]["generaciones"][2]["nombre"] == "Generación III"


# ------------------------------   Flexible Search   ------------------------------ #
def test_search_pokemon_by_partial_name_MATCH(client):
    response = client.get("/pokemon?nombre_parcial=bulba")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["nombre"] == "bulbasaur"
    assert response.json()[0]["tipos"][0]["nombre"] == "Veneno"
    assert response.json()[0]["tipos"][0]["id"] == 4
    assert response.json()[0]["generaciones"][2]["nombre"] == "Generación III"


def test_search_pokemon_by_partial_name_NOTMATCH(client):
    response = client.get("/pokemon?nombre_parcial=pikaaaaaaa&offset=0&limit=25")
    assert response.status_code == 404
    assert len(response.json()) == 1
    assert response.json()["detail"] == "Pokemon not found"


def test_search_pokemon_by_type_MATCH(client):
    response = client.get("/pokemon?tipo=4&offset=0&limit=25")  # Bulbasaur: Tipo 4, 12
    assert response.status_code == 200
    assert response.json()[0]["nombre"] == "bulbasaur"
    assert response.json()[0]["tipos"][0]["nombre"] == "Veneno"
    assert response.json()[0]["tipos"][0]["id"] == 4


def test_search_pokemon_by_type_NOTMATCH(client):
    response = client.get("/pokemon?tipo=132312&offset=0&limit=25")
    assert response.status_code == 404
    assert response.json()["detail"] == "Pokemon not found"


def test_search_pokemon_by_TYPE_PARTIAL_MATCH(client):
    response = client.get(
        "/pokemon?tipo=4&nombre_parcial=saur&offset=0&limit=25"
    )  # Bulbasaur: Tipo 4, 12
    assert response.status_code == 200
    assert response.json()[0]["nombre"] == "bulbasaur"
    assert response.json()[3]["nombre"] == "venusaur-mega"


def test_search_pokemon_by_TYPE_PARTIAL_NOTMATCH(client):
    response = client.get("/pokemon?tipo=4&nombre_parcial=pika&offset=0&limit=25")
    assert response.status_code == 404
    assert response.json()["detail"] == "Pokemon not found"

    response = client.get("/pokemon?tipo=3&nombre_parcial=bulba&offset=0&limit=25")
    assert response.status_code == 404
    assert response.json()["detail"] == "Pokemon not found"


# ------------------------------   Get Pokemon   ------------------------------ #
def test_get_pokemon_by_ID_MATCH(client):
    response = client.get("/pokemon/10023")
    assert response.status_code == 200
    assert response.json()["id"] == 10023
    assert response.json()["nombre"] == "kyurem-white"
    assert response.json()["tipos"][0]["nombre"] == "Hielo"
    assert (
        response.json()["movimientos_maquina"][0]["id"] == 15
        and response.json()["movimientos_maquina"][0]["nombre"] == "Corte"
    )
    assert (
        response.json()["movimientos_nivel"][0]["id"] == 58
        and response.json()["movimientos_nivel"][0]["nombre"] == "Rayo Hielo"
    )
    assert response.json()["movimientos_huevo"] == []


def test_get_pokemon_by_ID_NOTMATCH(client):
    response = client.get("/pokemon/100023")
    assert response.status_code == 404
    assert response.json()["detail"] == "Pokemon not found"

    response = client.get("/pokemon/asd")
    assert response.status_code == 422
