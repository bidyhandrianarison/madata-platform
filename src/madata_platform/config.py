import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from .exceptions import ConfigurationError

load_dotenv()

@dataclass(frozen=True)
class Settings:
    log_level: str
    log_file: Path | None
    data_dir: Path
    http_timeout: int
    worldbank_base_url: str

def _get_int(name: str, default: int) -> int:
    value = os.getenv(name, str(default))

    try:
        result = int(value)
    except ValueError as exc:
        raise ConfigurationError(
            f"La variable {name} doit être un entier."
        ) from exc

    if result <= 0:
        raise ConfigurationError(
            f"La variable {name} doit être supérieure à zéro."
        )

    return result

def load_settings() -> Settings:
    log_level = os.getenv("MADATA_LOG_LEVEL", "INFO").upper()


    allowed_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
    if log_level not in allowed_levels:
        raise ConfigurationError(f"Niveau de log invalide : {log_level}")

    log_file_value = os.getenv("MADATA_LOG_FILE", "").strip()

    return Settings(
        log_level=log_level,
        log_file=Path(log_file_value) if log_file_value else None,
        data_dir=Path(os.getenv("MADATA_DATA_DIR", "data")),
        http_timeout=_get_int("MADATA_HTTP_TIMEOUT", 30),
        worldbank_base_url=os.getenv(
            "MADATA_WORLDBANK_BASE_URL",
            "https://api.worldbank.org/v2"
        )
    )
