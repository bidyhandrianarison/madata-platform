from madata_platform.exceptions import (
    ConfigurationError,
    FilesystemError,
    HttpError,
    MadataError,
    ResponseParsingError,
)


def test_all_project_errors_inherit_from_madata_error():
    assert issubclass(ConfigurationError, MadataError)
    assert issubclass(HttpError, MadataError)
    assert issubclass(ResponseParsingError, MadataError)
    assert issubclass(FilesystemError, MadataError)

def test_http_error_keeps_status_code():
    error = HttpError("Service indisponible", status_code=503)

    assert str(error) == "Service indisponible"
    assert error.status_code == 503

def test_exception_can_keep_original_cause():
    original_error = ValueError("valeur invalide")

    try:
        raise ConfigurationError("Configuration incorrecte") from original_error
    except ConfigurationError as error:
        assert error.__cause__ is original_error
