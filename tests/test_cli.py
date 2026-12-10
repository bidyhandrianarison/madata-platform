from pathlib import Path
from unittest.mock import Mock

from madata_platform.cli import INDICATORS, main
from madata_platform.config import Settings
from madata_platform.exceptions import HttpError
from madata_platform.worldbank import WorldBankExtraction


def _settings(data_dir: Path) -> Settings:
    return Settings(
        log_level="INFO",
        log_file=None,
        data_dir=data_dir,
        http_timeout=5,
        worldbank_base_url="https://example.test/v2",
    )


def test_main_ingests_and_saves_all_indicators(monkeypatch, tmp_path, capsys):
    settings = _settings(tmp_path)
    observations = [{"date": "2024", "value": 1}]
    extraction = WorldBankExtraction(
        observations=observations,
        raw_responses=[b'{"page":1}'],
        request_parameters=[{"format": "json", "page": 1, "per_page": 100}],
    )
    fetch = Mock(return_value=extraction)
    save = Mock(
        side_effect=lambda *args, indicator_code, **kwargs: tmp_path / indicator_code
    )
    monkeypatch.setattr("madata_platform.cli.load_settings", lambda: settings)
    monkeypatch.setattr("madata_platform.cli.configure_logging", Mock())
    monkeypatch.setattr(
        "madata_platform.cli.fetch_indicator_with_raw_responses", fetch
    )
    monkeypatch.setattr("madata_platform.cli.save_snapshot", save)

    assert main() == 0

    assert [call.args for call in fetch.call_args_list] == [
        ("MDG", indicator) for indicator in INDICATORS
    ]
    assert save.call_count == len(INDICATORS)
    for call, indicator in zip(save.call_args_list, INDICATORS, strict=True):
        assert call.args == (observations,)
        assert call.kwargs == {
            "raw_responses": extraction.raw_responses,
            "request_parameters": extraction.request_parameters,
            "data_dir": tmp_path,
            "country_code": "MDG",
            "indicator_code": indicator,
        }
    output = capsys.readouterr()
    assert output.err == ""
    assert output.out.count("Succès") == len(INDICATORS)


def test_main_reports_extraction_failure_and_continues(monkeypatch, tmp_path, capsys):
    settings = _settings(tmp_path)
    extraction = WorldBankExtraction(
        observations=[],
        raw_responses=[b"[]"],
        request_parameters=[{"format": "json", "page": 1, "per_page": 100}],
    )
    fetch = Mock(side_effect=[HttpError("API indisponible"), extraction, extraction])
    save = Mock(return_value=tmp_path / "snapshot")
    monkeypatch.setattr("madata_platform.cli.load_settings", lambda: settings)
    monkeypatch.setattr("madata_platform.cli.configure_logging", Mock())
    monkeypatch.setattr(
        "madata_platform.cli.fetch_indicator_with_raw_responses", fetch
    )
    monkeypatch.setattr("madata_platform.cli.save_snapshot", save)

    assert main() == 1

    assert fetch.call_count == len(INDICATORS)
    assert save.call_count == len(INDICATORS) - 1
    output = capsys.readouterr()
    assert "Échec de l’indicateur SP.POP.TOTL" in output.err
    assert output.out.count("Succès") == len(INDICATORS) - 1


def test_main_returns_failure_when_snapshot_cannot_be_saved(
    monkeypatch, tmp_path, capsys
):
    settings = _settings(tmp_path)
    extraction = WorldBankExtraction(
        observations=[],
        raw_responses=[b"[]"],
        request_parameters=[{"format": "json", "page": 1, "per_page": 100}],
    )
    monkeypatch.setattr("madata_platform.cli.load_settings", lambda: settings)
    monkeypatch.setattr("madata_platform.cli.configure_logging", Mock())
    monkeypatch.setattr(
        "madata_platform.cli.fetch_indicator_with_raw_responses",
        Mock(return_value=extraction),
    )
    monkeypatch.setattr(
        "madata_platform.cli.save_snapshot",
        Mock(side_effect=OSError("disque plein")),
    )

    assert main() == 1

    output = capsys.readouterr()
    assert "Échec de l’indicateur SP.POP.TOTL" in output.err
    assert "disque plein" in output.err
    assert "Succès" not in output.out


def test_main_reports_invalid_configuration(monkeypatch, capsys):
    monkeypatch.setattr(
        "madata_platform.cli.load_settings",
        Mock(side_effect=ValueError("configuration invalide")),
    )
    configure = Mock()
    monkeypatch.setattr("madata_platform.cli.configure_logging", configure)

    assert main() == 1

    output = capsys.readouterr()
    assert "Échec de configuration" in output.err
    configure.assert_not_called()
