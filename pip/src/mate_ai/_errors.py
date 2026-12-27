from __future__ import annotations
from typing import Any, Optional


class MateError(Exception):
    def __init__(self, message: str, *, status: Optional[int] = None, code: Optional[str] = None,
                 type: Optional[str] = None, param: Optional[str] = None,
                 request_id: Optional[str] = None, body: Any = None) -> None:
        super().__init__(message)
        self.message = message
        self.status = status
        self.code = code
        self.type = type
        self.param = param
        self.request_id = request_id
        self.body = body


class MateAPIError(MateError):
    def __init__(self, body: dict, status: int, request_id: Optional[str] = None, raw: Any = None) -> None:
        super().__init__(body.get("message") or f"Mate API returned HTTP {status}", status=status,
                         code=body.get("code"), type=body.get("type"), param=body.get("param"),
                         request_id=request_id, body=raw)


class MateRateLimitError(MateAPIError):
    pass


class MateConnectionError(MateError):
    pass


class MateTimeoutError(MateConnectionError):
    def __init__(self, timeout: float) -> None:
        super().__init__(f"Mate request timed out after {timeout}s")
