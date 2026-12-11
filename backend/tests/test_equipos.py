import sys
import os

import pytest

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
models_dir = os.path.abspath(os.path.join(SCRIPT_PATH, ".."))
sys.path.insert(1, models_dir)

from unittest.mock import ANY, MagicMock

from fastapi.testclient import TestClient

from core.dependencies import get_DAL, get_session
from main import app
from schemas.common import NamedEntity as basico
from schemas.pokemon import (
    PokemonSummary as Simple_Pokemon,
    PokemonWithStats as PokemonConStats,
    Stats as Statistics,
)
from schemas.team import (
    TeamCreate,
    TeamResponse as Equipo,
    TeamSummary as EquipoShow,
    TeamDetail as EquipoConStats,
    TeamUpdate,
)
from schemas.member import (
    MemberResponse as Integrante,
    MemberWithStats as IntegranteConStats,
)
from tests.mock_utils import mock_session

client = TestClient(app)


@pytest.fixture(scope="function")
def mock_db() -> MagicMock:
    mock = MagicMock()
    app.dependency_overrides[get_DAL] = lambda: mock
    app.dependency_overrides[get_session] = lambda: mock_session
    return mock


def test_get_equipos(mock_db):
    mock_db.list_equipos.return_value = [
        EquipoShow(
            id=1,
            nombre="Team Rocket",
            generacion=basico(id=2, nombre="Generación II"),
            cant_integrantes=2,
        ),
        EquipoShow(
            id=2,
            nombre="Team Aqua",
            generacion=basico(id=5, nombre="Generación V"),
            cant_integrantes=1,
        ),
    ]

    response = client.get(
        "/equipos/",
    )

    assert response.status_code == 200
    content = response.json()
    assert len(content) == 2

    mock_db.list_equipos.assert_called_once_with(mock_session, ANY)


def test_get_equipo(mock_db):
    id = 1
    mock_db.show_equipo.return_value = Equipo(
        id=id,
        nombre="Team Rocket",
        generacion=basico(id=2, nombre="Generación II"),
        integrantes=[],
    )

    response = client.get(
        "/equipos/1",
    )

    assert response.status_code == 200
    content = response.json()
    assert content["id"] == 1
    assert content["nombre"] == "Team Rocket"
    assert content["generacion"] == basico(id=2, nombre="Generación II").model_dump()
    assert content["integrantes"] == []

    mock_db.show_equipo.assert_called_once_with(mock_session, id)


def test_create_equipo(mock_db):
    id = 1
    mock_db.add_equipo.return_value = Equipo(
        id=id,
        nombre="Team Rocket",
        generacion=basico(id=2, nombre="Generación II"),
        integrantes=[],
    )

    response = client.post(
        "/equipos/", json={"nombre": "Team Rocket", "id_generacion": 2}
    )

    assert response.status_code == 201
    content = response.json()
    assert content["id"] == 1
    assert content["nombre"] == "Team Rocket"
    assert content["generacion"] == basico(id=2, nombre="Generación II").model_dump()
    assert content["integrantes"] == []

    mock_db.add_equipo.assert_called_once_with(
        mock_session, TeamCreate(nombre="Team Rocket", id_generacion=2)
    )


def test_update_equipo(mock_db):
    id = 1
    mock_db.update_equipo.return_value = Equipo(
        id=id,
        nombre="Team Rocket",
        generacion=basico(id=4, nombre="Generación IV"),
        integrantes=[],
    )

    body = {"nombre": "Team Rocket", "id_generacion": 4}
    response = client.put("/equipos/1", json=body)

    assert response.status_code == 200
    content = response.json()
    assert content["id"] == 1
    assert content["nombre"] == "Team Rocket"
    assert content["generacion"] == basico(id=4, nombre="Generación IV").model_dump()
    assert content["integrantes"] == []

    mock_db.update_equipo.assert_called_once_with(
        mock_session, id, TeamUpdate(nombre="Team Rocket", id_generacion=4)
    )


def test_delete_equipo(mock_db):
    id = 1
    meowth = PokemonConStats(
        id=52,
        nombre="Meowth",
        imagen="aaaaaaa",
        tipos=[basico(id=1, nombre="Normal")],
        generaciones=[basico(id=2, nombre="Generación II")],
        estadisticas=Statistics(
            **{
                "ataque": 80,
                "defensa": 40,
                "ataque_especial": 30,
                "defensa_especial": 70,
                "HP": 100,
                "velocidad": 80,
            }
        ),
    )
    mock_db.delete_equipo.return_value = EquipoConStats(
        id=id,
        nombre="Team Rocket",
        generacion=basico(id=2, nombre="Generación II"),
        integrantes=[
            IntegranteConStats(id=1, apodo="meowth", pokemon=meowth, movimientos=[])
        ],
    )

    response = client.delete(
        "/equipos/1",
    )

    assert response.status_code == 200
    content = response.json()
    assert content["id"] == 1
    assert content["nombre"] == "Team Rocket"
    assert content["generacion"] == basico(id=2, nombre="Generación II").model_dump()
    integrante_con_stats = IntegranteConStats(
            id=1,
            apodo="meowth",
            pokemon=meowth,
            movimientos=[],
        ).model_dump(by_alias=True)
    assert content["integrantes"] == [integrante_con_stats]
    mock_db.delete_equipo.assert_called_once_with(mock_session, id)
