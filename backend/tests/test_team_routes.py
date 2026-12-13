import os
import sys

import pytest

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
models_dir = os.path.abspath(os.path.join(SCRIPT_PATH, ".."))
sys.path.insert(1, models_dir)

from unittest.mock import ANY, MagicMock

from fastapi.testclient import TestClient

from core.dependencies import get_database, get_session
from main import app
from schemas.common import NamedEntity
from schemas.member import MemberResponse, MemberWithStats
from schemas.pokemon import PokemonSummary, PokemonWithStats, Stats
from schemas.team import (
    TeamCreate,
    TeamDetail,
    TeamResponse,
    TeamSummary,
    TeamUpdate,
)
from tests.mock_utils import mock_session

client = TestClient(app)


@pytest.fixture(scope="function")
def mock_db() -> MagicMock:
    mock = MagicMock()
    app.dependency_overrides[get_database] = lambda: mock
    app.dependency_overrides[get_session] = lambda: mock_session
    return mock


def test_list_teams(mock_db):
    mock_db.list_teams.return_value = [
        TeamSummary(
            id=1,
            name="Team Rocket",
            generation=NamedEntity(id=2, name="Generación II"),
            member_count=2,
        ),
        TeamSummary(
            id=2,
            name="Team Aqua",
            generation=NamedEntity(id=5, name="Generación V"),
            member_count=1,
        ),
    ]

    response = client.get("/teams/")

    assert response.status_code == 200
    content = response.json()
    assert len(content) == 2

    mock_db.list_teams.assert_called_once_with(mock_session, ANY)


def test_list_teams_non_int_id_returns_422(mock_db):
    response = client.get("/teams/?id=abc")
    assert response.status_code == 422


def test_get_team(mock_db):
    team_id = 1
    mock_db.get_team_detail.return_value = TeamResponse(
        id=team_id,
        name="Team Rocket",
        generation=NamedEntity(id=2, name="Generación II"),
        members=[],
    )

    response = client.get("/teams/1")

    assert response.status_code == 200
    content = response.json()
    assert content["id"] == 1
    assert content["name"] == "Team Rocket"
    assert content["generation"] == NamedEntity(id=2, name="Generación II").model_dump()
    assert content["members"] == []

    mock_db.get_team_detail.assert_called_once_with(mock_session, team_id)


def test_create_team(mock_db):
    team_id = 1
    mock_db.create_team.return_value = TeamResponse(
        id=team_id,
        name="Team Rocket",
        generation=NamedEntity(id=2, name="Generación II"),
        members=[],
    )

    response = client.post(
        "/teams/", json={"name": "Team Rocket", "generation_id": 2}
    )

    assert response.status_code == 201
    content = response.json()
    assert content["id"] == 1
    assert content["name"] == "Team Rocket"
    assert content["generation"] == NamedEntity(id=2, name="Generación II").model_dump()
    assert content["members"] == []

    mock_db.create_team.assert_called_once_with(
        mock_session, TeamCreate(name="Team Rocket", generation_id=2)
    )


def test_update_team(mock_db):
    team_id = 1
    mock_db.update_team.return_value = TeamResponse(
        id=team_id,
        name="Team Rocket",
        generation=NamedEntity(id=4, name="Generación IV"),
        members=[],
    )

    body = {"name": "Team Rocket", "generation_id": 4}
    response = client.put("/teams/1", json=body)

    assert response.status_code == 200
    content = response.json()
    assert content["id"] == 1
    assert content["name"] == "Team Rocket"
    assert content["generation"] == NamedEntity(id=4, name="Generación IV").model_dump()
    assert content["members"] == []

    mock_db.update_team.assert_called_once_with(
        mock_session, team_id, TeamUpdate(name="Team Rocket", generation_id=4)
    )


def test_delete_team(mock_db):
    team_id = 1
    meowth = PokemonWithStats(
        id=52,
        name="Meowth",
        image="aaaaaaa",
        types=[NamedEntity(id=1, name="Normal")],
        generations=[NamedEntity(id=2, name="Generación II")],
        stats=Stats(
            attack=80,
            defense=40,
            special_attack=30,
            special_defense=70,
            hp=100,
            speed=80,
        ),
    )
    mock_db.delete_team.return_value = TeamDetail(
        id=team_id,
        name="Team Rocket",
        generation=NamedEntity(id=2, name="Generación II"),
        members=[
            MemberWithStats(id=1, nickname="meowth", pokemon=meowth, moves=[])
        ],
    )

    response = client.delete("/teams/1")

    assert response.status_code == 200
    content = response.json()
    assert content["id"] == 1
    assert content["name"] == "Team Rocket"
    assert content["generation"] == NamedEntity(id=2, name="Generación II").model_dump()
    member_with_stats = MemberWithStats(
        id=1,
        nickname="meowth",
        pokemon=meowth,
        moves=[],
    ).model_dump(by_alias=True)
    assert content["members"] == [member_with_stats]
    mock_db.delete_team.assert_called_once_with(mock_session, team_id)
