class MadataError(Exception):
    """Erreur de base du projet."""


class ConfigurationError(MadataError):
    """Configuration absente ou invalide."""


class HttpError(MadataError):
    """Erreur lors d'un appel HTTP."""

    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


class ResponseParsingError(MadataError):
    """Réponse reçue mais impossible à analyser."""


class FilesystemError(MadataError):
    """Erreur de lecture ou d'écriture sur le disque."""
