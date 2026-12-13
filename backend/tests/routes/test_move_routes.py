from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from core.dependencies import get_database, get_session
from database import Database
from main import app
from schemas.common import NamedEntity
from schemas.move import MoveDetail, MoveResponse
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


def test_list_moves_forwards_pagination_and_filters(mock_db):
    mock_db.list_moves.return_value = [
        MoveResponse(
            id=1,
            name="Destructor",
            generation=NamedEntity(id=1, name="Generación I"),
            type=NamedEntity(id=1, name="Normal"),
            category="físico",
            power=40,
            accuracy=100,
            power_points=35,
            effect="Inflicts regular damage.",
        )
    ]
    resp = client.get("/moves?offset=2&limit=10")
    assert resp.status_code == 200
    assert resp.json()[0]["name"] == "Destructor"
    mock_db.list_moves.assert_called_once_with(mock_session, 2, 10)

    mock_db.query_moves.return_value = []
    resp_search = client.get("/moves?partial_name=dulce&type_id=12&offset=1&limit=15")
    assert resp_search.status_code == 200
    mock_db.query_moves.assert_called_once_with(
        mock_session,
        partial_name="dulce",
        type_id=12,
        limit=15,
        offset=1,
    )


def test_list_moves_validation_errors(mock_db):
    assert client.get("/moves?limit=51").status_code == 422
    assert client.get("/moves?limit=0").status_code == 422
    assert client.get("/moves?limit=-1").status_code == 422
    assert client.get("/moves?offset=-1").status_code == 422

    mock_db.query_moves.return_value = []
    assert client.get("/moves?partial_name=Pu%C3%B1o%20Fuego").status_code == 200
    assert client.get("/moves?partial_name=a_b").status_code == 400


def test_get_move_detail_found_404_and_422(mock_db):
    mock_db.get_move_detail.return_value = [
        MoveDetail(
            id=230,
            name="Dulce Aroma",
            generation=NamedEntity(id=2, name="Generación II"),
            type=NamedEntity(id=1, name="Normal"),
            category="estado",
            power=0,
            accuracy=100,
            power_points=20,
            effect="Lowers evasion.",
        )
    ]
    resp = client.get("/moves/230")
    assert resp.status_code == 200
    assert resp.json()["id"] == 230

    mock_db.get_move_detail.return_value = [
        MoveDetail(
            id=165,
            name="Forcejeo",
            generation=NamedEntity(id=1, name="Generación I"),
            type=NamedEntity(id=1, name="Normal"),
            category="físico",
            power=50,
            accuracy=100,
            power_points=1,
            effect="Inflicts regular damage.",
        )
    ]
    resp_no_learners = client.get("/moves/165")
    assert resp_no_learners.status_code == 200
    assert resp_no_learners.json()["level_pokemon"] == []

    mock_db.get_move_detail.return_value = []
    assert client.get("/moves/9999").status_code == 404
    assert client.get("/moves/abc").status_code == 422
