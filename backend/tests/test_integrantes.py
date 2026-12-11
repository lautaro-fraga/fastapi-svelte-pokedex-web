import sys
import os

from schemas.common import NamedEntity as basico

SCRIPT_PATH = os.path.dirname(os.path.abspath(__file__))
models_dir = os.path.abspath(os.path.join(SCRIPT_PATH, ".."))
sys.path.insert(1, models_dir)

from unittest.mock import MagicMock

from fastapi.testclient import TestClient
import pytest
from core.dependencies import get_DAL
from main import app
from schemas.move import MoveResponse as Movimiento
from schemas.member import (
    MemberResponse as Integrante,
    MemberCreate as IntegranteUpsert,
    MemberMoveCreate as MovimientoInput,
    MemberUpdate as IntegranteUpdateInput,
)
from database import Database
from tests.mock_utils import mock_session
from fastapi import HTTPException, status
from schemas.pokemon import PokemonSummary as Simple_Pokemon


client = TestClient(app)


@pytest.fixture
def mock_db():
    mock = MagicMock(Database)
    app.dependency_overrides[get_DAL] = lambda: mock
    return mock


def test_agregar_integrante_valido(mock_db):
    pokemon = Simple_Pokemon(
        id=1,
        nombre="bulbasaur",
        imagen="url",
        tipos=[basico(id=12, nombre="Planta"), basico(id=4, nombre="Veneno")],
        generaciones=[basico(id=1, nombre="Generacion I")],
    )
    mock_db.agregar_integrante.return_value = Integrante(
        id=1, apodo="Champion", pokemon=pokemon, movimientos=[]
    )
    response = client.post(
        "/equipos/1/integrantes", json={"id_pokemon": 1, "apodo": "Champion"}
    )

    assert response.status_code == 201
    content = response.json()
    assert content["id"] == 1
    assert content["apodo"] == "Champion"
    assert content["pokemon"]["id"] == 1

    mock_db.agregar_integrante.assert_called_once_with(
        mock_session, 1, IntegranteUpsert(id_pokemon=1, apodo="Champion")
    )


def test_agregar_integrante_invalido(mock_db):
    mock_db.agregar_integrante.side_effect = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="El pokemon no es válido para esta generación",
    )
    response = client.post(
        "/equipos/1/integrantes", json={"id_pokemon": 591, "apodo": "Champion"}
    )

    assert response.status_code == 400


def test_agregar_integrante_equipo_lleno(mock_db):
    mock_db.agregar_integrante.side_effect = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="El equipo ya tiene 6 integrantes",
    )
    response = client.post(
        "/equipos/1/integrantes", json={"id_pokemon": 1, "apodo": "Error"}
    )

    assert response.status_code == 400


def test_agregar_movimiento_valido(mock_db):
    mock_db.agregar_movimiento_a_integrante.return_value = Movimiento(
        id=230,
        nombre="Dulce Aroma",
        generaciones=basico(id=1, nombre="Generacion I"),
        tipos=basico(id=12, nombre="Planta"),
        categoria="",
        potencia=0,
        precision=100,
        puntos_de_poder=10,
        efecto="",
    )
    response = client.post(
        "/equipos/1/integrantes/1/movimientos", json={"id_movimiento": 230}
    )

    assert response.status_code == 201
    content = response.json()
    assert content["id"] == 230
    assert content["nombre"] == "Dulce Aroma"

    mock_db.agregar_movimiento_a_integrante.assert_called_once_with(
        mock_session, 1, 1, MovimientoInput(id_movimiento=230)
    )


def test_agregar_movimiento_invalido(mock_db):
    mock_db.agregar_movimiento_a_integrante.side_effect = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST, detail="Movimiento inválido"
    )
    response = client.post(
        "/equipos/1/integrantes/1/movimientos", json={"id_movimiento": 1}
    )

    assert response.status_code == 400


def test_agregar_movimiento_integrante_lleno(mock_db):
    mock_db.agregar_movimiento_a_integrante.side_effect = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="El integrante ya tiene 4 movimientos",
    )
    response = client.post(
        "/equipos/1/integrantes/1/movimientos", json={"id_movimiento": 230}
    )

    assert response.status_code == 400


def test_agregar_movimiento_inexistente(mock_db):
    mock_db.agregar_movimiento_a_integrante.side_effect = HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="Movimiento not found"
    )
    response = client.post(
        "/equipos/1/integrantes/1/movimientos", json={"id_movimiento": 999999}
    )

    assert response.status_code == 404


def test_editar_integrante(mock_db):
    generaciones = basico(id=1, nombre="Generacion I")
    pokemon = Simple_Pokemon(
        id=1,
        nombre="bulbasaur",
        imagen="url",
        tipos=[basico(id=12, nombre="Planta"), basico(id=4, nombre="Veneno")],
        generaciones=[generaciones],
    )
    movimientos = [
        Movimiento(
            id=230,
            nombre="Dulce Aroma",
            generaciones=generaciones,
            tipos=basico(id=12, nombre="Planta"),
            categoria="",
            potencia=0,
            precision=100,
            puntos_de_poder=10,
            efecto="",
        )
    ]

    mock_db.editar_integrante_equipo.return_value = Integrante(
        id=1,
        apodo="Champion",
        pokemon=pokemon,
        movimientos=movimientos,
    )
    response = client.put(
        "/equipos/1/integrantes/1", json={"apodo": "Champion", "movimientos": [230]}
    )

    assert response.status_code == 200
    content = response.json()
    assert content["apodo"] == "Champion"
    assert content["movimientos"][0]["id"] == 230

    mock_db.editar_integrante_equipo.assert_called_once_with(
        mock_session, 1, 1, IntegranteUpdateInput(apodo="Champion", movimientos=[230])
    )


def test_editar_integrante_movimiento_extra(mock_db):
    mock_db.editar_integrante_equipo.side_effect = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Un integrante no puede tener más de 4 movimientos",
    )
    response = client.put(
        "/equipos/1/integrantes/1",
        json={"apodo": "Champion", "movimientos": [230, 230, 230, 230, 230]},
    )

    assert response.status_code == 400


def test_editar_integrante_movimiento_invalido(mock_db):
    mock_db.editar_integrante_equipo.side_effect = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=f"El movimiento 1 no es válido para el Pokémon 1",
    )
    response = client.put(
        "/equipos/1/integrantes/1", json={"apodo": "Champion", "movimientos": [1]}
    )

    assert response.status_code == 400


def test_eliminar_integrante(mock_db):
    generaciones = basico(id=1, nombre="Generacion I")
    pokemon = Simple_Pokemon(
        id=1,
        nombre="bulbasaur",
        imagen="url",
        tipos=[basico(id=12, nombre="Planta"), basico(id=4, nombre="Veneno")],
        generaciones=[generaciones],
    )
    movimientos = [
        Movimiento(
            id=230,
            nombre="Dulce Aroma",
            generaciones=generaciones,
            tipos=basico(id=12, nombre="Planta"),
            categoria="",
            potencia=0,
            precision=100,
            puntos_de_poder=10,
            efecto="",
        )
    ]
    mock_db.eliminar_integrante_equipo.return_value = Integrante(
        id=1, apodo="Champion", pokemon=pokemon, movimientos=[]
    )
    response = client.delete("/equipos/1/integrantes/1")

    assert response.status_code == 200
    content = response.json()
    assert content["id"] == 1
    assert content["apodo"] == "Champion"
    assert content["pokemon"]["nombre"] == "bulbasaur"

    mock_db.eliminar_integrante_equipo.assert_called_once_with(mock_session, 1, 1)


def test_eliminar_integrante_inexistente(mock_db):
    mock_db.eliminar_integrante_equipo.side_effect = HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="Integrante not found"
    )
    response = client.delete("/equipos/1/integrantes/10")

    assert response.status_code == 404
