from __future__ import annotations

from typing import Any

from ._client import AsyncMateClient, MateClient
from ._errors import (MateAPIError, MateConnectionError, MateError, MateRateLimitError,
                      MateTimeoutError)
from ._version import __version__
from .resources import AsyncResponses, Responses


class Mate(MateClient):
    """Synchronous Mate client."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.responses = Responses(self)


class AsyncMate(AsyncMateClient):
    """Asynchronous Mate client."""

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self.responses = AsyncResponses(self)


__all__ = ["Mate", "AsyncMate", "MateClient", "AsyncMateClient", "Responses", "AsyncResponses",
           "MateError", "MateAPIError", "MateRateLimitError", "MateConnectionError",
           "MateTimeoutError", "__version__"]
