import json
from pathlib import Path

import pytest

from madata_platform.raw_storage import save_snapshot

RAW_RESPONSE = b'[{"page":1,"pages":1},[{"date":"2024","value":31964956}]]'
REQUEST_PARAMETERS = [{"format": "json", "page": 1, "per_page": 100}]


def test_save_snapshot_writes_response_and_manifest(tmp_path):
    observations = [{"date": "2024", "value": 31964956}]

    run_dir = save_snapshot(
        observations,
        raw_responses=[RAW_RESPONSE],
        request_parameters=REQUEST_PARAMETERS,
        data_dir=tmp_path,
        country_code="MDG",
        indicator_code="SP.POP.TOTL",
    )

    response_path = run_dir / "responses" / "page-001.json"
    response = response_path.read_bytes()
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))

    assert response == RAW_RESPONSE
    assert json.loads(response)[0]["pages"] == 1
    assert manifest["source"] == "worldbank"
    assert manifest["country"] == "MDG"
    assert manifest["indicator"] == "SP.POP.TOTL"
    assert manifest["status"] == "success"
    assert manifest["row_count"] == 1
    assert manifest["parameters"] == REQUEST_PARAMETERS
    assert manifest["response_files"] == ["responses/page-001.json"]


def test_save_snapshot_creates_a_new_directory_on_rerun(tmp_path):
    observations = [{"date": "2024", "value": 31964956}]

    first_run = save_snapshot(
        observations,
        raw_responses=[RAW_RESPONSE],
        request_parameters=REQUEST_PARAMETERS,
        data_dir=tmp_path,
        country_code="MDG",
        indicator_code="SP.POP.TOTL",
    )
    second_run = save_snapshot(
        observations,
        raw_responses=[RAW_RESPONSE],
        request_parameters=REQUEST_PARAMETERS,
        data_dir=tmp_path,
        country_code="MDG",
        indicator_code="SP.POP.TOTL",
    )

    assert first_run != second_run
    assert (first_run / "responses" / "page-001.json").exists()
    assert (second_run / "responses" / "page-001.json").exists()


def test_failed_snapshot_write_preserves_previous_success(tmp_path, monkeypatch):
    observations = [{"date": "2024", "value": 31964956}]
    first_run = save_snapshot(
        observations,
        raw_responses=[RAW_RESPONSE],
        request_parameters=REQUEST_PARAMETERS,
        data_dir=tmp_path,
        country_code="MDG",
        indicator_code="SP.POP.TOTL",
    )

    original_write_text = Path.write_text

    def fail_on_manifest(path, *args, **kwargs):
        if path.name == "manifest.json":
            raise OSError("Echec d'écriture simulé")
        return original_write_text(path, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", fail_on_manifest)

    with pytest.raises(OSError, match="Echec d'écriture simulé"):
        save_snapshot(
            observations,
            raw_responses=[RAW_RESPONSE],
            request_parameters=REQUEST_PARAMETERS,
            data_dir=tmp_path,
            country_code="MDG",
            indicator_code="SP.POP.TOTL",
        )

    assert (first_run / "responses" / "page-001.json").exists()
    assert (first_run / "manifest.json").exists()


def test_save_snapshot_rejects_path_traversal(tmp_path):
    with pytest.raises(ValueError, match="Identifiant invalide"):
        save_snapshot(
            [],
            raw_responses=[RAW_RESPONSE],
            request_parameters=REQUEST_PARAMETERS,
            data_dir=tmp_path,
            country_code="..",
            indicator_code="SP.POP.TOTL",
        )

    assert not (tmp_path / "raw").exists()
