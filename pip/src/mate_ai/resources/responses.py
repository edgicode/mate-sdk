from __future__ import annotations

from typing import TYPE_CHECKING, Any, AsyncIterator, Dict, Iterator, Optional, Union
from urllib.parse import quote

if TYPE_CHECKING:
    from .._client import AsyncMateClient, MateClient


class Responses:
    def __init__(self, client: "MateClient") -> None:
        self._client = client

    def create(self, *, model: str, input: Any, stream: bool = False,
               headers: Optional[Dict[str, str]] = None, timeout: Optional[float] = None,
               max_retries: Optional[int] = None, idempotency_key: Optional[str] = None,
               **params: Any) -> Union[Dict[str, Any], Iterator[Dict[str, Any]]]:
        body = {"model": model, "input": input, **params}
        if stream:
            body["stream"] = True
            return self._client.stream("/v1/responses", body, headers=headers, timeout=timeout,
                                       idempotency_key=idempotency_key)
        return self._client.request("POST", "/v1/responses", json_body=body, headers=headers,
                                    timeout=timeout, max_retries=max_retries,
                                    idempotency_key=idempotency_key)

    def retrieve(self, response_id: str, **opts: Any) -> Dict[str, Any]:
        return self._client.request("GET", f"/v1/responses/{quote(response_id, safe='')}", **opts)


class AsyncResponses:
    def __init__(self, client: "AsyncMateClient") -> None:
        self._client = client

    async def create(self, *, model: str, input: Any, stream: bool = False,
                     headers: Optional[Dict[str, str]] = None, timeout: Optional[float] = None,
                     max_retries: Optional[int] = None, idempotency_key: Optional[str] = None,
                     **params: Any) -> Union[Dict[str, Any], AsyncIterator[Dict[str, Any]]]:
        body = {"model": model, "input": input, **params}
        if stream:
            body["stream"] = True
            return self._client.stream("/v1/responses", body, headers=headers, timeout=timeout,
                                       idempotency_key=idempotency_key)
        return await self._client.request("POST", "/v1/responses", json_body=body, headers=headers,
                                          timeout=timeout, max_retries=max_retries,
                                          idempotency_key=idempotency_key)

    async def retrieve(self, response_id: str, **opts: Any) -> Dict[str, Any]:
        return await self._client.request("GET", f"/v1/responses/{quote(response_id, safe='')}", **opts)
