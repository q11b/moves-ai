class ShortfilmError(Exception):
    """Base exception for this package."""


class ApiError(ShortfilmError):
    """Raised when API returns an invalid or failed response."""


class PollingTimeoutError(ShortfilmError):
    """Raised when polling exceeds allowed attempts or timeout."""

