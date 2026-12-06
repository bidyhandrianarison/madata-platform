import json
import logging

from madata_platform.config import load_settings
from madata_platform.logging_config import JsonFormatter, configure_logging


def test_log_is_structured_json():
    formatter = JsonFormatter()

    record = logging.LogRecord(
        name="madata_platform",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="Requête World Bank réussie",
        args=(),
        exc_info=None,
    )

    record.event = "worldbank_request_succeeded"
    record.country="MDG"

    output = formatter.format(record)
    payload = json.loads(output)

    assert payload["level"] == "INFO"
    assert payload["logger"] == "madata_platform"
    assert payload["message"] == "Requête World Bank réussie"
    assert payload["event"] == "worldbank_request_succeeded"
    assert payload["country"] == "MDG"

def test_configure_logging_is_idempotent():
    settings = load_settings()
    configure_logging(settings)

    root_logger = logging.getLogger()
    handler_count = len(root_logger.handlers)

    configure_logging(settings)

    assert len(root_logger.handlers) == handler_count
