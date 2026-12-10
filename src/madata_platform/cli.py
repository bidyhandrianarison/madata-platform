import sys

from .config import load_settings
from .exceptions import MadataError
from .logging_config import configure_logging
from .raw_storage import save_snapshot
from .worldbank import fetch_indicator_with_raw_responses

COUNTRY_CODE = "MDG"
INDICATORS = (
    "SP.POP.TOTL",
    "NY.GDP.MKTP.CD",
    "SL.UEM.TOTL.ZS",
)


def main() -> int:
    """Ingest the three configured World Bank indicators for Madagascar."""
    try:
        settings = load_settings()
        configure_logging(settings)
    except (MadataError, OSError, ValueError) as exc:
        print(f"Échec de configuration : {exc}", file=sys.stderr)
        return 1

    failed = False
    for indicator_code in INDICATORS:
        try:
            extraction = fetch_indicator_with_raw_responses(
                COUNTRY_CODE, indicator_code
            )
            run_dir = save_snapshot(
                extraction.observations,
                raw_responses=extraction.raw_responses,
                request_parameters=extraction.request_parameters,
                data_dir=settings.data_dir,
                country_code=COUNTRY_CODE,
                indicator_code=indicator_code,
            )
        except (MadataError, OSError, ValueError) as exc:
            failed = True
            print(
                f"Échec de l’indicateur {indicator_code} : {exc}",
                file=sys.stderr,
            )
            continue

        print(
            f"Succès {indicator_code} : {len(extraction.observations)} "
            f"observations — snapshot {run_dir}"
        )

    return 1 if failed else 0
