from typing import Any, Optional


class MateError(Exception):
    """Base exception for all Mate AI SDK errors."""


class MateAPIError(MateError):
    """Raised when the Mate AI API returns a non-2xx HTTP response."""

    def __init__(
        self,
        message: str,
        *,
        status: int,
        code: Optional[str] = None,
        request_id: Optional[str] = None,
        body: Any = None,
    ) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.request_id = request_id
        self.body = body


class APIConnectionError(MateError):
    """Raised when a network or connection error occurs."""

    def __init__(self, message: str, *, cause: Optional[BaseException] = None) -> None:
        super().__init__(message)
        self.cause = cause


class APITimeoutError(APIConnectionError):
    """Raised when a request exceeds its timeout."""

    def __init__(self, timeout: float) -> None:
        super().__init__(f"Request timed out after {timeout}s")
