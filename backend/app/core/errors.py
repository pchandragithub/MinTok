"""Application error types."""


class MinTokError(Exception):
    """Base application exception."""

    code = "mintok_error"
    status_code = 500

    def __init__(self, message: str, *, details: dict | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}


class ProviderConfigurationError(MinTokError):
    """Raised when the configured AI provider cannot be called."""

    code = "provider_configuration_error"
    status_code = 500


class ProviderRequestError(MinTokError):
    """Raised when the upstream AI provider returns an error."""

    code = "provider_request_error"

    def __init__(
        self,
        message: str,
        *,
        status_code: int = 502,
        details: dict | None = None,
    ) -> None:
        super().__init__(message, details=details)
        self.status_code = status_code


class UnsupportedFeatureError(MinTokError):
    """Raised when a requested feature is intentionally unsupported."""

    code = "unsupported_feature"
    status_code = 501
