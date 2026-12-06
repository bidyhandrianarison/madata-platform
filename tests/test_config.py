import pytest

from madata_platform.config import load_settings
from madata_platform.exceptions import ConfigurationError


def test_load_settings_uses_defaults(monkeypatch):
    for name in (
        "MADATA_LOG_LEVEL",
        "MADATA_LOG_FILE",
        "MADATA_DATA_DIR",
        "MADATA_HTTP_TIMEOUT",
        "MADATA_WORLDBANK_BASE_URL"
    ):
        monkeypatch.delenv(name, raising=False)

        settings = load_settings()

        assert settings.log_level == "INFO"
        assert settings.http_timeout == 30
        assert settings.data_dir.name == "data"


def test_environment_overrides_defaults(monkeypatch):
    monkeypatch.setenv("MADATA_LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("MADATA_HTTP_TIMEOUT", "10")

    settings = load_settings()

    assert settings.log_level == "DEBUG"
    assert settings.http_timeout == 10

def test_invalid_timeout_raises_error(monkeypatch):
    monkeypatch.setenv("MADATA_HTTP_TIMEOUT", "abc")

    with pytest.raises(ConfigurationError):
        load_settings()
