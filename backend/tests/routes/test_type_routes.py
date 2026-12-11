from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from core.dependencies import get_database, get_session
from database import Database
from main import app
from schemas.common import NamedEntity, TypeWithWeaknesses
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


def test_list_types(mock_db):
    mock_db.list_types.return_value = [
        TypeWithWeaknesses(
            id=12,
            name="Planta",
            weaknesses=[NamedEntity(id=10, name="Fuego")],
        )
    ]
    resp = client.get("/types/")
    assert resp.status_code == 200
    assert resp.json() == [
        {
            "id": 12,
            "name": "Planta",
            "weaknesses": [{"id": 10, "name": "Fuego"}],
        }
    ]
    mock_db.list_types.assert_called_once_with(mock_session)
