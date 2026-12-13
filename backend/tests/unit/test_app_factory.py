import asyncio
import importlib
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from main import create_app


def test_import_main_has_no_db_side_effects(monkeypatch, tmp_path):
    db_path = tmp_path / "should_not_exist.db"
    monkeypatch.setenv("POKEDEX_DB_PATH", str(db_path))

    import main

    importlib.reload(main)
    assert not db_path.exists()


def test_create_app_registers_expected_english_paths():
    app = create_app()
    paths = set(app.openapi()["paths"].keys())

    expected = {
        "/generations",
        "/moves",
        "/moves/{id}",
        "/pokemon",
        "/pokemon/{id}",
        "/teams/",
        "/teams/{id}",
        "/teams/{team_id}/members/",
        "/teams/{team_id}/members/{member_id}/",
        "/teams/{team_id}/members/{member_id}/moves",
        "/types/",
    }
    assert expected.issubset(paths)

    legacy_spanish = {
        "/generaciones",
        "/movimientos",
        "/movimientos/{id}",
        "/equipos/",
        "/equipos/{id}",
        "/tipos/",
    }
    assert paths.isdisjoint(legacy_spanish)


def test_cors_preflight_allows_origin():
    app = create_app()
    client = TestClient(app)
    resp = client.options(
        "/pokemon",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert resp.status_code == 200
    assert resp.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_lifespan_calls_init_seeder_and_dal_in_order(monkeypatch):
    import core.lifespan as lifespan_mod

    call_order = []

    def fake_init_db(reset=False):
        call_order.append(("init_db", reset))

    class FakeSeeder:
        def __init__(self, engine):
            self.engine = engine

        def seed_if_needed(self):
            call_order.append(("seed_if_needed", self.engine))

    def fake_init_dal():
        call_order.append(("init_data_access_layer",))

    monkeypatch.setattr(lifespan_mod, "init_db", fake_init_db)
    monkeypatch.setattr(lifespan_mod, "get_engine", lambda: "fake-engine")
    monkeypatch.setattr(lifespan_mod, "Seeder", FakeSeeder)
    monkeypatch.setattr(lifespan_mod, "init_data_access_layer", fake_init_dal)

    async def run():
        async with lifespan_mod.lifespan(MagicMock()):
            pass

    asyncio.run(run())
    assert call_order == [
        ("init_db", lifespan_mod.settings.reset_db),
        ("seed_if_needed", "fake-engine"),
        ("init_data_access_layer",),
    ]


def test_init_db_on_empty_existing_file_creates_tables(monkeypatch, tmp_path):
    from sqlalchemy import inspect

    import database.engine as engine_mod
    from core.config import Settings

    empty_db = tmp_path / "empty.db"
    empty_db.touch()

    monkeypatch.setattr(
        engine_mod, "settings", Settings(sqlite_file_path=empty_db, reset_db=False)
    )
    monkeypatch.setattr(engine_mod, "_engine", None)

    engine_mod.init_db(reset=False)
    tables = set(inspect(engine_mod.get_engine()).get_table_names())
    assert {"pokemon", "move", "team", "member"}.issubset(tables)

    engine_mod._engine.dispose()
    engine_mod._engine = None
