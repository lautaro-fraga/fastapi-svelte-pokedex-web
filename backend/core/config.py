from dataclasses import dataclass, field
import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent


def _env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _env_list(name: str, default: list[str]) -> list[str]:
    raw = os.getenv(name)
    if raw is None:
        return list(default)
    items = [item.strip() for item in raw.split(",") if item.strip()]
    return items or list(default)


@dataclass(frozen=True)
class Settings:
    sqlite_file_path: Path = field(
        default_factory=lambda: Path(
            os.getenv("POKEDEX_DB_PATH", str(BACKEND_DIR / "database.db"))
        )
    )
    db_echo: bool = field(default_factory=lambda: _env_bool("POKEDEX_DB_ECHO", False))
    reset_db: bool = field(default_factory=lambda: _env_bool("POKEDEX_RESET_DB", False))
    cors_origins: list[str] = field(
        default_factory=lambda: _env_list("POKEDEX_CORS_ORIGINS", ["*"])
    )


settings = Settings()
