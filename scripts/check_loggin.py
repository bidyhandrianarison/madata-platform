import logging

from madata_platform.config import load_settings
from madata_platform.logging_config import configure_logging

settings = load_settings()
configure_logging(settings)

logger = logging.getLogger("madata_platform")

logger.info(
    "Requête World Bank réussie",
    extra={
        "event": "worldbank_request_succeeded",
        "country": "MDG",
        "indicator": "population"
    }
)
