from pathlib import Path

from core.config import Settings


def test_settings_defaults(monkeypatch):
    for var in (
        "POKEDEX_DB_PATH",
        "POKEDEX_DB_ECHO",
        "POKEDEX_RESET_DB",
        "POKEDEX_CORS_ORIGINS",
    ):
        monkeypatch.delenv(var, raising=False)

    cfg = Settings()
    assert cfg.db_echo is False
    assert cfg.reset_db is False
    assert cfg.cors_origins == ["*"]
    assert cfg.sqlite_file_path.name == "database.db"


def test_settings_env_parsing(monkeypatch):
    monkeypatch.setenv("POKEDEX_DB_PATH", "/tmp/custom.db")
    monkeypatch.setenv("POKEDEX_DB_ECHO", "true")
    monkeypatch.setenv("POKEDEX_RESET_DB", "1")
    monkeypatch.setenv("POKEDEX_CORS_ORIGINS", "http://localhost:5173, https://example.com")

    cfg = Settings()
    assert cfg.sqlite_file_path == Path("/tmp/custom.db")
    assert cfg.db_echo is True
    assert cfg.reset_db is True
    assert cfg.cors_origins == ["http://localhost:5173", "https://example.com"]


def test_settings_empty_cors_falls_back_to_default(monkeypatch):
    monkeypatch.setenv("POKEDEX_CORS_ORIGINS", "  ,  ")
    cfg = Settings()
    assert cfg.cors_origins == ["*"]
