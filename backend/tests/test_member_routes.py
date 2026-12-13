import os
import sys

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
models_dir = os.path.abspath(os.path.join(SCRIPT_PATH, ".."))
sys.path.insert(1, models_dir)

from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException, status
from fastapi.testclient import TestClient

from core.dependencies import get_database, get_session
from database import Database
from main import app
from schemas.common import NamedEntity
from schemas.member import (
    MemberCreate,
    MemberMoveCreate,
    MemberResponse,
    MemberUpdate,
)
from schemas.move import MoveResponse
from schemas.pokemon import PokemonSummary
from tests.mock_utils import mock_session

client = TestClient(app)


@pytest.fixture
def mock_db():
    mock = MagicMock(Database)
    app.dependency_overrides[get_database] = lambda: mock
    app.dependency_overrides[get_session] = lambda: mock_session
    return mock


def test_add_member_valid(mock_db):
    pokemon = PokemonSummary(
        id=1,
        name="bulbasaur",
        image="url",
        types=[NamedEntity(id=12, name="Planta"), NamedEntity(id=4, name="Veneno")],
        generations=[NamedEntity(id=1, name="Generacion I")],
    )
    mock_db.add_member.return_value = MemberResponse(
        id=1, nickname="Champion", pokemon=pokemon, moves=[]
    )
    response = client.post(
        "/teams/1/members/", json={"pokemon_id": 1, "nickname": "Champion"}
    )

    assert response.status_code == 201
    content = response.json()
    assert content["id"] == 1
    assert content["nickname"] == "Champion"
    assert content["pokemon"]["id"] == 1

    mock_db.add_member.assert_called_once_with(
        mock_session, 1, MemberCreate(pokemon_id=1, nickname="Champion")
    )


def test_add_member_invalid(mock_db):
    mock_db.add_member.side_effect = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Pokemon is not valid for this generation",
    )
    response = client.post(
        "/teams/1/members/", json={"pokemon_id": 591, "nickname": "Champion"}
    )

    assert response.status_code == 400


def test_add_member_team_full(mock_db):
    mock_db.add_member.side_effect = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Team already has 6 members",
    )
    response = client.post(
        "/teams/1/members/", json={"pokemon_id": 1, "nickname": "Error"}
    )

    assert response.status_code == 400


def test_add_move_valid(mock_db):
    mock_db.add_move_to_member.return_value = MoveResponse(
        id=230,
        name="Dulce Aroma",
        generation=NamedEntity(id=1, name="Generacion I"),
        type=NamedEntity(id=12, name="Planta"),
        category="",
        power=0,
        accuracy=100,
        power_points=10,
        effect="",
    )
    response = client.post(
        "/teams/1/members/1/moves", json={"move_id": 230}
    )

    assert response.status_code == 201
    content = response.json()
    assert content["id"] == 230
    assert content["name"] == "Dulce Aroma"

    mock_db.add_move_to_member.assert_called_once_with(
        mock_session, 1, 1, MemberMoveCreate(move_id=230)
    )


def test_add_move_invalid(mock_db):
    mock_db.add_move_to_member.side_effect = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid move"
    )
    response = client.post(
        "/teams/1/members/1/moves", json={"move_id": 1}
    )

    assert response.status_code == 400


def test_add_move_member_full(mock_db):
    mock_db.add_move_to_member.side_effect = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Member already has 4 moves",
    )
    response = client.post(
        "/teams/1/members/1/moves", json={"move_id": 230}
    )

    assert response.status_code == 400


def test_add_move_non_existent(mock_db):
    mock_db.add_move_to_member.side_effect = HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="Move not found"
    )
    response = client.post(
        "/teams/1/members/1/moves", json={"move_id": 999999}
    )

    assert response.status_code == 404


def test_update_member(mock_db):
    generation = NamedEntity(id=1, name="Generacion I")
    pokemon = PokemonSummary(
        id=1,
        name="bulbasaur",
        image="url",
        types=[NamedEntity(id=12, name="Planta"), NamedEntity(id=4, name="Veneno")],
        generations=[generation],
    )
    moves = [
        MoveResponse(
            id=230,
            name="Dulce Aroma",
            generation=generation,
            type=NamedEntity(id=12, name="Planta"),
            category="",
            power=0,
            accuracy=100,
            power_points=10,
            effect="",
        )
    ]

    mock_db.update_member.return_value = MemberResponse(
        id=1,
        nickname="Champion",
        pokemon=pokemon,
        moves=moves,
    )
    response = client.put(
        "/teams/1/members/1/", json={"nickname": "Champion", "moves": [230]}
    )

    assert response.status_code == 200
    content = response.json()
    assert content["nickname"] == "Champion"
    assert content["moves"][0]["id"] == 230

    mock_db.update_member.assert_called_once_with(
        mock_session, 1, 1, MemberUpdate(nickname="Champion", moves=[230])
    )


def test_update_member_nickname_only_returns_200(mock_db):
    generation = NamedEntity(id=1, name="Generacion I")
    pokemon = PokemonSummary(
        id=1,
        name="bulbasaur",
        image="url",
        types=[NamedEntity(id=12, name="Planta")],
        generations=[generation],
    )
    mock_db.update_member.return_value = MemberResponse(
        id=1,
        nickname="OnlyNick",
        pokemon=pokemon,
        moves=[],
    )
    response = client.put("/teams/1/members/1/", json={"nickname": "OnlyNick"})
    assert response.status_code == 200
    assert response.json()["nickname"] == "OnlyNick"
    mock_db.update_member.assert_called_once_with(
        mock_session, 1, 1, MemberUpdate(nickname="OnlyNick", moves=None)
    )


def test_update_member_extra_move(mock_db):
    mock_db.update_member.side_effect = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="A member cannot have more than 4 moves",
    )
    response = client.put(
        "/teams/1/members/1/",
        json={"nickname": "Champion", "moves": [230, 230, 230, 230, 230]},
    )

    assert response.status_code == 400


def test_update_member_invalid_move(mock_db):
    mock_db.update_member.side_effect = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Move 1 is not valid for Pokemon 1",
    )
    response = client.put(
        "/teams/1/members/1/", json={"nickname": "Champion", "moves": [1]}
    )

    assert response.status_code == 400


def test_delete_member(mock_db):
    generation = NamedEntity(id=1, name="Generacion I")
    pokemon = PokemonSummary(
        id=1,
        name="bulbasaur",
        image="url",
        types=[NamedEntity(id=12, name="Planta"), NamedEntity(id=4, name="Veneno")],
        generations=[generation],
    )
    mock_db.delete_member.return_value = MemberResponse(
        id=1, nickname="Champion", pokemon=pokemon, moves=[]
    )
    response = client.delete("/teams/1/members/1/")

    assert response.status_code == 200
    content = response.json()
    assert content["id"] == 1
    assert content["nickname"] == "Champion"
    assert content["pokemon"]["name"] == "bulbasaur"

    mock_db.delete_member.assert_called_once_with(mock_session, 1, 1)


def test_delete_member_non_existent(mock_db):
    mock_db.delete_member.side_effect = HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="Member not found"
    )
    response = client.delete("/teams/1/members/10/")

    assert response.status_code == 404
