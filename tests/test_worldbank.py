import json
from unittest.mock import Mock

import pytest
import requests

from madata_platform.config import Settings
from madata_platform.exceptions import HttpError, ResponseParsingError
from madata_platform.worldbank import (
    fetch_indicator,
    fetch_indicator_with_raw_responses,
)


def test_fetch_indicator_returns_one_page(monkeypatch, tmp_path):
    settings = Settings(
        log_level="INFO",
        log_file=None,
        data_dir=tmp_path,
        http_timeout=7,
        worldbank_base_url="https://example.test/v2",
    )
    monkeypatch.setattr("madata_platform.worldbank.load_settings", lambda: settings)

    observation = {
        "indicator": {"id": "SP.POP.TOTL", "value": "Population, total"},
        "country": {"id": "MG", "value": "Madagascar"},
        "countryiso3code": "MDG",
        "date": "2024",
        "value": 31964956,
        "unit": "",
        "obs_status": "",
        "decimal": 0,
    }

    raw_payload = [{"page": 1, "pages": 1}, [observation]]
    response = Mock()
    response.json.return_value = raw_payload
    response.content = json.dumps(raw_payload).encode("utf-8")
    get_mock = Mock(return_value=response)
    monkeypatch.setattr("madata_platform.worldbank.requests.get", get_mock)

    result = fetch_indicator_with_raw_responses("MDG", "SP.POP.TOTL")

    assert result.observations == [observation]
    assert result.raw_responses == [response.content]
    assert result.request_parameters == [
        {"format": "json", "page": 1, "per_page": 100}
    ]
    get_mock.assert_called_once_with(
        "https://example.test/v2/country/MDG/indicator/SP.POP.TOTL",
        params={"format": "json", "page": 1, "per_page": 100},
        timeout=7,
    )
    response.raise_for_status.assert_called_once_with()

    get_mock.reset_mock()
    legacy_result = fetch_indicator("MDG", "SP.POP.TOTL")

    assert legacy_result == [observation]
    get_mock.assert_called_once()


def test_fetch_indicator_collects_all_pages(monkeypatch, tmp_path):
    settings = Settings(
        log_level="INFO",
        log_file=None,
        data_dir=tmp_path,
        http_timeout=7,
        worldbank_base_url="https://example.test/v2",
    )
    monkeypatch.setattr(
        "madata_platform.worldbank.load_settings",
        lambda: settings,
    )

    observation_2024 = {
        "indicator": {"id": "SP.POP.TOTL", "value": "Population, total"},
        "country": {"id": "MG", "value": "Madagascar"},
        "countryiso3code": "MDG",
        "date": "2024",
        "value": 31964956,
        "unit": "",
        "obs_status": "",
        "decimal": 0,
    }
    observation_2023 = dict(
        observation_2024,
        date="2023",
        value=31195932,
    )

    page_one = Mock()
    page_one_payload = [
        {"page": 1, "pages": 2},
        [observation_2024],
    ]
    page_one.json.return_value = page_one_payload
    page_one.content = json.dumps(page_one_payload).encode("utf-8")

    page_two = Mock()
    page_two_payload = [
        {"page": 2, "pages": 2},
        [observation_2023],
    ]
    page_two.json.return_value = page_two_payload
    page_two.content = json.dumps(page_two_payload).encode("utf-8")

    get_mock = Mock(side_effect=[page_one, page_two])
    monkeypatch.setattr("madata_platform.worldbank.requests.get", get_mock)

    result = fetch_indicator_with_raw_responses("MDG", "SP.POP.TOTL")

    assert result.observations == [observation_2024, observation_2023]
    assert result.raw_responses == [page_one.content, page_two.content]
    assert [params["page"] for params in result.request_parameters] == [1, 2]
    assert [
        request.kwargs["params"]["page"] for request in get_mock.call_args_list
    ] == [1, 2]


def test_fetch_indicator_rejects_invalid_payload(monkeypatch, tmp_path):
    settings = Settings(
        log_level="INFO",
        log_file=None,
        data_dir=tmp_path,
        http_timeout=7,
        worldbank_base_url="https://example.test/v2",
    )
    monkeypatch.setattr(
        "madata_platform.worldbank.load_settings",
        lambda: settings,
    )

    response = Mock()
    response.json.return_value = [{"page": 1}, []]
    monkeypatch.setattr(
        "madata_platform.worldbank.requests.get",
        Mock(return_value=response),
    )

    with pytest.raises(ResponseParsingError, match="Nombre de pages invalide"):
        fetch_indicator("MDG", "SP.POP.TOTL")


def test_fetch_indicator_wraps_http_error(monkeypatch, tmp_path):
    settings = Settings(
        log_level="INFO",
        log_file=None,
        data_dir=tmp_path,
        http_timeout=7,
        worldbank_base_url="https://example.test/v2",
    )
    monkeypatch.setattr(
        "madata_platform.worldbank.load_settings",
        lambda: settings,
    )

    response = Mock()
    response.raise_for_status.side_effect = requests.HTTPError(
        "Service indisponible",
        response=Mock(status_code=503),
    )
    monkeypatch.setattr(
        "madata_platform.worldbank.requests.get",
        Mock(return_value=response),
    )

    with pytest.raises(HttpError) as error:
        fetch_indicator("MDG", "SP.POP.TOTL")

    assert error.value.status_code == 503


def test_fetch_indicator_wraps_network_error(monkeypatch, tmp_path):
    settings = Settings(
        log_level="INFO",
        log_file=None,
        data_dir=tmp_path,
        http_timeout=7,
        worldbank_base_url="https://example.test/v2",
    )
    monkeypatch.setattr(
        "madata_platform.worldbank.load_settings",
        lambda: settings,
    )
    monkeypatch.setattr(
        "madata_platform.worldbank.requests.get",
        Mock(side_effect=requests.Timeout("Délai dépassé")),
    )

    with pytest.raises(HttpError) as error:
        fetch_indicator("MDG", "SP.POP.TOTL")

    assert error.value.status_code is None
