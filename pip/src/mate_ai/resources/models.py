from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, Mapping, Optional

if TYPE_CHECKING:
    from .._client import AsyncMateAI, MateAI


class Models:
    def __init__(self, client: MateAI) -> None:
        self._client = client

    def list(
        self,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> Dict[str, Any]:
        return self._client.request(
            "GET",
            "/v1/models",
            timeout=timeout,
            max_retries=max_retries,
            headers=headers,
        )


class AsyncModels:
    def __init__(self, client: AsyncMateAI) -> None:
        self._client = client

    async def list(
        self,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> Dict[str, Any]:
        return await self._client.request(
            "GET",
            "/v1/models",
            timeout=timeout,
            max_retries=max_retries,
            headers=headers,
        )
