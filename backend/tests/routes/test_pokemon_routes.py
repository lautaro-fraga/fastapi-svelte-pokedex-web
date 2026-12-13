from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from core.dependencies import get_database, get_session
from database import Database
from main import app
from schemas.common import NamedEntity
from schemas.pokemon import PokemonDetail, PokemonSummary, Stats
from tests.mock_utils import mock_session

client = TestClient(app)


@pytest.fixture
def mock_db():
    mock = MagicMock(Database)
    app.dependency_overrides[get_database] = lambda: mock
    app.dependency_overrides[get_session] = lambda: mock_session
    try:
        yield mock
    finally:
        app.dependency_overrides.clear()


def test_list_pokemon_forwards_pagination(mock_db):
    mock_db.list_pokemon.return_value = [
        PokemonSummary(
            id=1,
            name="bulbasaur",
            image="url",
            types=[NamedEntity(id=12, name="Planta")],
            generations=[NamedEntity(id=1, name="Generación I")],
        )
    ]
    resp = client.get("/pokemon?offset=5&limit=10")
    assert resp.status_code == 200
    assert resp.json()[0]["name"] == "bulbasaur"
    mock_db.list_pokemon.assert_called_once_with(mock_session, offset=5, limit=10)


def test_list_pokemon_search_forwards_params(mock_db):
    mock_db.search_pokemon.return_value = []
    resp = client.get("/pokemon?partial_name=bulba&type_id=12&offset=0&limit=20")
    assert resp.status_code == 404
    assert resp.json()["detail"] == "Pokemon not found"
    mock_db.search_pokemon.assert_called_once_with(
        mock_session, offset=0, limit=20, partial_name="bulba", type_id=12
    )

    mock_db.search_pokemon.return_value = [
        PokemonSummary(
            id=1,
            name="bulbasaur",
            image="url",
            types=[NamedEntity(id=12, name="Planta")],
            generations=[NamedEntity(id=1, name="Generación I")],
        )
    ]
    resp_ok = client.get("/pokemon?partial_name=bulba&type_id=12&offset=0&limit=20")
    assert resp_ok.status_code == 200
    assert resp_ok.json()[0]["name"] == "bulbasaur"


def test_list_pokemon_limit_over_50_returns_422(mock_db):
    assert client.get("/pokemon?limit=51").status_code == 422
    assert client.get("/pokemon?limit=0").status_code == 422
    assert client.get("/pokemon?limit=-1").status_code == 422
    assert client.get("/pokemon?offset=-1").status_code == 422


def test_get_pokemon_by_id_and_invalid_id(mock_db):
    mock_db.get_pokemon.return_value = [
        PokemonDetail(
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
    ]
    resp = client.get("/pokemon/1")
    assert resp.status_code == 200
    assert resp.json()["id"] == 1
    mock_db.get_pokemon.assert_called_once_with(mock_session, 1)

    mock_db.get_pokemon.return_value = []
    resp_empty = client.get("/pokemon/999999")
    assert resp_empty.status_code == 404
    assert resp_empty.json()["detail"] == "Pokemon not found"

    resp_bad = client.get("/pokemon/not-an-int")
    assert resp_bad.status_code == 422
