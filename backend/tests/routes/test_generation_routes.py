from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from core.dependencies import get_database, get_session
from database import Database
from main import app
from schemas.common import NamedEntity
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


def test_list_generations(mock_db):
    mock_db.list_generations.return_value = [
        NamedEntity(id=1, name="Generación I"),
        NamedEntity(id=2, name="Generación II"),
    ]
    resp = client.get("/generations")
    assert resp.status_code == 200
    assert resp.json() == [
        {"id": 1, "name": "Generación I"},
        {"id": 2, "name": "Generación II"},
    ]
    mock_db.list_generations.assert_called_once_with(mock_session)
