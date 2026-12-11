import os
import sys

import pytest
from fastapi import testclient
from sqlmodel import Session, SQLModel, create_engine, pool

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)

from core.dependencies import get_database, get_session
from database import Database
from database.seed.seeder import SeedDB
from main import app


@pytest.fixture(scope="session")
def engine():
    """Create an in-memory SQLite DB seeded once per test session."""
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
    db_instance = Database()

    def get_mock_database() -> Database:
        return db_instance

    def override_get_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_database] = get_mock_database
    app.dependency_overrides[get_session] = override_get_session

    yield testclient.TestClient(app)


# ------------------------------   get_move   ------------------------------ #
def test_show_move_match(client):
    response = client.get("/moves/230")
    assert response.status_code == 200
    assert response.json()["machine_pokemon"][0]["name"] == "bulbasaur"
    assert response.json()["name"] == "Dulce Aroma"

    response = client.get("/moves/113")
    assert response.status_code == 200
    assert response.json()["egg_pokemon"][0]["name"] == "bulbasaur"
    assert response.json()["name"] == "Pantalla de Luz"


def test_show_move_not_match(client):
    response = client.get("/moves/1233")
    assert response.status_code == 404
    assert response.json()["detail"] == "Move not found"


def test_show_move_invalid_input(client):
    response = client.get("/moves/1233a")
    assert response.status_code == 422


# ------------------------------   list_moves   ------------------------------ #
def test_list_moves(client):
    response = client.get("/moves?offset=0&limit=25")
    assert response.status_code == 200
    assert response.json()[0]["name"] == "Destructor"
    assert (
        response.json()[0]["effect"]
        == "Inflicts regular damage with no additional effect."
    )
    response = client.get("/moves?offset=843&limit=25")
    assert response.status_code == 200
    assert response.json()[0]["name"] == "Cielo Oscuro"
    assert (
        response.json()[0]["effect"]
        == "Changes the weather to Shadow Sky for five turns."
    )

    response = client.get("/moves?offset=10000&limit=25")
    assert response.status_code == 200
    assert response.json() == []


# ------------------------------   list_pokemon   ------------------------------ #
def test_list_pokemon(client):
    response = client.get("/pokemon?offset=0&limit=25")
    assert response.status_code == 200
    assert len(response.json()) == 25
    assert response.json()[0]["name"] == "bulbasaur"
    assert response.json()[0]["types"][0]["name"] == "Veneno"
    assert response.json()[0]["generations"][2]["name"] == "Generación III"

    assert response.json()[24]["name"] == "pikachu"
    assert response.json()[24]["types"][0]["name"] == "Eléctrico"
    assert response.json()[24]["generations"][2]["name"] == "Generación III"


# ------------------------------   Flexible Search   ------------------------------ #
def test_search_pokemon_by_partial_name_match(client):
    response = client.get("/pokemon?partial_name=bulba")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "bulbasaur"
    assert response.json()[0]["types"][0]["name"] == "Veneno"
    assert response.json()[0]["types"][0]["id"] == 4
    assert response.json()[0]["generations"][2]["name"] == "Generación III"


def test_search_pokemon_by_partial_name_not_match(client):
    response = client.get("/pokemon?partial_name=pikaaaaaaa&offset=0&limit=25")
    assert response.status_code == 404
    assert len(response.json()) == 1
    assert response.json()["detail"] == "Pokemon not found"


def test_search_pokemon_by_type_match(client):
    response = client.get("/pokemon?type_id=4&offset=0&limit=25")
    assert response.status_code == 200
    assert response.json()[0]["name"] == "bulbasaur"
    assert response.json()[0]["types"][0]["name"] == "Veneno"
    assert response.json()[0]["types"][0]["id"] == 4


def test_search_pokemon_by_type_not_match(client):
    response = client.get("/pokemon?type_id=132312&offset=0&limit=25")
    assert response.status_code == 404
    assert response.json()["detail"] == "Pokemon not found"


def test_search_pokemon_by_type_partial_match(client):
    response = client.get("/pokemon?type_id=4&partial_name=saur&offset=0&limit=25")
    assert response.status_code == 200
    assert response.json()[0]["name"] == "bulbasaur"
    assert response.json()[3]["name"] == "venusaur-mega"


def test_search_pokemon_by_type_partial_not_match(client):
    response = client.get("/pokemon?type_id=4&partial_name=pika&offset=0&limit=25")
    assert response.status_code == 404
    assert response.json()["detail"] == "Pokemon not found"

    response = client.get("/pokemon?type_id=3&partial_name=bulba&offset=0&limit=25")
    assert response.status_code == 404
    assert response.json()["detail"] == "Pokemon not found"


# ------------------------------   Get Pokemon   ------------------------------ #
def test_get_pokemon_by_id_match(client):
    response = client.get("/pokemon/10023")
    assert response.status_code == 200
    assert response.json()["id"] == 10023
    assert response.json()["name"] == "kyurem-white"
    assert response.json()["types"][0]["name"] == "Hielo"
    assert (
        response.json()["machine_moves"][0]["id"] == 15
        and response.json()["machine_moves"][0]["name"] == "Corte"
    )
    assert (
        response.json()["level_moves"][0]["id"] == 58
        and response.json()["level_moves"][0]["name"] == "Rayo Hielo"
    )
    assert response.json()["egg_moves"] == []


def test_get_pokemon_by_id_not_match(client):
    response = client.get("/pokemon/100023")
    assert response.status_code == 404
    assert response.json()["detail"] == "Pokemon not found"

    response = client.get("/pokemon/asd")
    assert response.status_code == 422
