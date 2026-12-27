from __future__ import annotations

from typing import TYPE_CHECKING, Any, Dict, Mapping, Optional

if TYPE_CHECKING:
    from .._client import AsyncMateAI, MateAI


class Batches:
    def __init__(self, client: MateAI) -> None:
        self._client = client

    def create(
        self,
        *,
        input_file_id: str,
        endpoint: str = "/v1/chat/completions",
        completion_window: str = "24h",
        metadata: Optional[Mapping[str, str]] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> Dict[str, Any]:
        body: Dict[str, Any] = {
            "input_file_id": input_file_id,
            "endpoint": endpoint,
            "completion_window": completion_window,
        }
        if metadata is not None:
            body["metadata"] = dict(metadata)
        return self._client.request(
            "POST",
            "/v1/batches",
            json_body=body,
            timeout=timeout,
            max_retries=max_retries,
            headers=headers,
        )

    def list(
        self,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> Dict[str, Any]:
        return self._client.request(
            "GET",
            "/v1/batches",
            timeout=timeout,
            max_retries=max_retries,
            headers=headers,
        )


class AsyncBatches:
    def __init__(self, client: AsyncMateAI) -> None:
        self._client = client

    async def create(
        self,
        *,
        input_file_id: str,
        endpoint: str = "/v1/chat/completions",
        completion_window: str = "24h",
        metadata: Optional[Mapping[str, str]] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> Dict[str, Any]:
        body: Dict[str, Any] = {
            "input_file_id": input_file_id,
            "endpoint": endpoint,
            "completion_window": completion_window,
        }
        if metadata is not None:
            body["metadata"] = dict(metadata)
        return await self._client.request(
            "POST",
            "/v1/batches",
            json_body=body,
            timeout=timeout,
            max_retries=max_retries,
            headers=headers,
        )

    async def list(
        self,
        *,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> Dict[str, Any]:
        return await self._client.request(
            "GET",
            "/v1/batches",
            timeout=timeout,
            max_retries=max_retries,
            headers=headers,
        )
