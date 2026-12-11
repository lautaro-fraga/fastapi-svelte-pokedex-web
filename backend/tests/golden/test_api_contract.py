import json
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine, pool

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from database.database import Database
from database.seed import SeedDB
from dependencies.dependencies import get_DAL, get_session
from main import app

SNAPSHOTS_DIR = Path(__file__).resolve().parent / "snapshots"
UPDATE_GOLDEN = os.environ.get("UPDATE_GOLDEN") == "1"


@pytest.fixture(scope="module")
def golden_engine():
    """In-memory SQLite engine seeded from CSVs for golden contract tests."""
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
def golden_client(golden_engine):
    """FastAPI TestClient wired to the seeded in-memory SQLite engine."""
    db_instance = Database()

    def override_get_dal() -> Database:
        return db_instance

    def override_get_session():
        with Session(golden_engine) as session:
            yield session

    app.dependency_overrides[get_DAL] = override_get_dal
    app.dependency_overrides[get_session] = override_get_session
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


def assert_matches_snapshot(name: str, data: object) -> None:
    """Compare JSON-serializable data against a golden snapshot file."""
    SNAPSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    snapshot_path = SNAPSHOTS_DIR / f"{name}.json"

    if UPDATE_GOLDEN:
        snapshot_path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        return

    assert snapshot_path.exists(), (
        f"Missing golden snapshot: {snapshot_path}. "
        "Run with UPDATE_GOLDEN=1 to generate."
    )
    expected = json.loads(snapshot_path.read_text(encoding="utf-8"))
    assert data == expected


@pytest.mark.parametrize(
    ("snapshot_name", "path"),
    [
        ("pokemon_list", "/pokemon?limit=5"),
        ("pokemon_1", "/pokemon/1"),
        ("pokemon_search_bulba", "/pokemon?nombre_parcial=bulba"),
        ("movimientos_list", "/movimientos?limit=5"),
        ("movimiento_230", "/movimientos/230"),
        ("generaciones", "/generaciones"),
        ("tipos", "/tipos/"),
    ],
)
def test_read_endpoints_contract(golden_client: TestClient, snapshot_name: str, path: str) -> None:
    """Verify read-only API responses match golden contract snapshots."""
    response = golden_client.get(path)
    assert response.status_code == 200
    assert_matches_snapshot(snapshot_name, response.json())


def test_team_flow_contract(golden_client: TestClient) -> None:
    """Verify create -> add member -> add move -> edit -> show -> delete team flow."""
    create_resp = golden_client.post(
        "/equipos/",
        json={"nombre": "Golden Team", "id_generacion": 1},
    )
    assert create_resp.status_code == 201
    created_team = create_resp.json()
    team_id = created_team["id"]

    add_member_resp = golden_client.post(
        f"/equipos/{team_id}/integrantes/",
        json={"id_pokemon": 1, "apodo": "Bulby"},
    )
    assert add_member_resp.status_code == 201
    added_member = add_member_resp.json()
    member_id = added_member["id"]

    add_move_resp = golden_client.post(
        f"/equipos/{team_id}/integrantes/{member_id}/movimientos",
        json={"id_movimiento": 22},
    )
    assert add_move_resp.status_code == 201
    added_move = add_move_resp.json()

    edit_member_resp = golden_client.put(
        f"/equipos/{team_id}/integrantes/{member_id}/",
        json={"apodo": "Bulby Pro", "movimientos": [22]},
    )
    assert edit_member_resp.status_code == 200
    edited_member = edit_member_resp.json()

    show_resp = golden_client.get(f"/equipos/{team_id}")
    assert show_resp.status_code == 200
    shown_team = show_resp.json()

    delete_resp = golden_client.delete(f"/equipos/{team_id}")
    assert delete_resp.status_code == 200
    deleted_team = delete_resp.json()

    flow_payload = {
        "create": created_team,
        "add_member": added_member,
        "add_move": added_move,
        "edit_member": edited_member,
        "show": shown_team,
        "delete": deleted_team,
    }
    assert_matches_snapshot("team_flow", flow_payload)
