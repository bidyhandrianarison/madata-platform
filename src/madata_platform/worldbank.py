import logging
from collections.abc import Mapping
from dataclasses import dataclass
from urllib.parse import quote

import requests

from .config import load_settings
from .exceptions import HttpError, ResponseParsingError

DEFAULT_PER_PAGE = 100
Observation = dict[str, object]
RequestParameters = dict[str, int | str]

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class WorldBankExtraction:
    observations: list[Observation]
    raw_responses: list[bytes]
    request_parameters: list[RequestParameters]


def _parse_page(payload: object, expected_page: int) -> tuple[int, list[Observation]]:
    if not isinstance(payload, list) or len(payload) != 2:
        raise ResponseParsingError("Format de réponse World Bank invalide.")

    metadata, raw_observations = payload

    if not isinstance(metadata, Mapping):
        raise ResponseParsingError("Métadonnées de pagination invalides.")

    page = metadata.get("page")
    pages = metadata.get("pages")

    if (
        not isinstance(page, int)
        or isinstance(page, bool)
        or page != expected_page
    ):
        raise ResponseParsingError("Numéro de page inattendu.")

    if not isinstance(pages, int) or isinstance(pages, bool) or pages < 0:
        raise ResponseParsingError("Nombre de pages invalide")

    if raw_observations is None:
        raw_observations = []

    if not isinstance(raw_observations, list):
        raise ResponseParsingError("Liste d'observations invalide")

    observations: list[Observation] = []

    for item in raw_observations:
        if not isinstance(item, Mapping):
            raise ResponseParsingError("Observation invalide.")

        if not isinstance(item.get("date"), str):
            raise ResponseParsingError("Date d'observation invalide")

        value = item.get("value")
        if value is not None and (
            not isinstance(value, (int, float)) or isinstance(value, bool)
        ):
            raise ResponseParsingError("Valeur d'observation invalide")

        for field in ("indicator", "country"):
            identifier = item.get(field)
            if not isinstance(identifier, Mapping) or not isinstance(
                identifier.get("id"), str
            ):
                raise ResponseParsingError(f"Identifiant {field} invalide")

        if not isinstance(item.get("countryiso3code"), str):
            raise ResponseParsingError("Code pays ISO invalide")

        observations.append(dict(item))
    return pages, observations


def _fetch_page(
    url: str, *, page: int, per_page: int, timeout: int
) -> tuple[int, list[Observation], bytes, RequestParameters]:
    params: RequestParameters = {
        "format": "json",
        "page": page,
        "per_page": per_page,
    }
    try:
        response = requests.get(
            url,
            params=params,
            timeout=timeout,
        )
        response.raise_for_status()
    except requests.HTTPError as exc:
        status_code = exc.response.status_code if exc.response is not None else None
        raise HttpError(
            f"Erreur HTTP World Bank: {status_code}", status_code=status_code
        ) from exc
    except requests.RequestException as exc:
        raise HttpError("Erreur réseau lors de l'appel World Bank") from exc

    try:
        payload = response.json()
    except ValueError as exc:
        raise ResponseParsingError(
            "La réponse World Bank n'est pas un JSON valide"
        ) from exc

    pages, observations = _parse_page(payload, expected_page=page)
    return pages, observations, response.content, params


def fetch_indicator_with_raw_responses(
    country_code: str, indicator_code: str
) -> WorldBankExtraction:
    country_code = country_code.strip()
    indicator_code = indicator_code.strip()
    if not country_code or not indicator_code:
        raise ValueError("Le pays et le code indicateur sont obligatoires.")

    settings = load_settings()
    url = (
        f"{settings.worldbank_base_url.rstrip('/')}"
        f"/country/{quote(country_code, safe='')}"
        f"/indicator/{quote(indicator_code, safe='')}"
    )

    pages, observations, raw_response, request_parameters = _fetch_page(
        url, page=1, per_page=DEFAULT_PER_PAGE, timeout=settings.http_timeout
    )
    raw_responses = [raw_response]
    all_request_parameters = [request_parameters]

    if pages == 0:
        return WorldBankExtraction(
            observations, raw_responses, all_request_parameters
        )

    for page in range(2, pages + 1):
        (
            next_pages,
            next_observations,
            next_raw_response,
            next_parameters,
        ) = _fetch_page(
            url, page=page, per_page=DEFAULT_PER_PAGE, timeout=settings.http_timeout
        )

        if next_pages != pages:
            raise ResponseParsingError(
                "Le nombre de pages a changé pendant l'extraction"
            )

        observations.extend(next_observations)
        raw_responses.append(next_raw_response)
        all_request_parameters.append(next_parameters)

    logger.info(
        "Extraction World Bank terminée",
        extra={
            "event": "worldbank_indicator_fetched",
            "country": country_code,
            "indicator": indicator_code,
        },
    )
    return WorldBankExtraction(
        observations, raw_responses, all_request_parameters
    )


def fetch_indicator(country_code: str, indicator_code: str) -> list[Observation]:
    """Renvoie les observations de toutes les pages pour compatibilité."""
    return fetch_indicator_with_raw_responses(
        country_code, indicator_code
    ).observations
