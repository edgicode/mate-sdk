from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import json
import os
import random
import time
from typing import Any, AsyncIterator, Dict, Iterator, Mapping, Optional

import httpx

from ._errors import APIConnectionError, APITimeoutError, MateAPIError, MateError
from ._streaming import aparse_sse_stream, parse_sse_stream
from ._version import __version__
from .resources.batches import AsyncBatches, Batches
from .resources.chat import AsyncChat, Chat
from .resources.models import AsyncModels, Models

DEFAULT_BASE_URL = "https://ai-api.edgicode.com"
DEFAULT_TIMEOUT = 60.0
DEFAULT_MAX_RETRIES = 2


def _should_retry_status(status: int) -> bool:
    return status in (408, 409, 429) or status >= 500


def _retry_delay(attempt: int, retry_after_header: Optional[str]) -> float:
    if retry_after_header:
        try:
            seconds = float(retry_after_header)
            if seconds >= 0:
                return min(seconds, 30.0)
        except ValueError:
            pass
        try:
            target = parsedate_to_datetime(retry_after_header)
            if target.tzinfo is None:
                target = target.replace(tzinfo=timezone.utc)
            delta = (target - datetime.now(timezone.utc)).total_seconds()
            return min(max(delta, 0.0), 30.0)
        except (TypeError, ValueError):
            pass
    base = min(0.5 * (2 ** attempt), 8.0)
    return base + random.uniform(0.0, 0.25)


def _build_api_error(response: httpx.Response) -> MateAPIError:
    request_id = response.headers.get("x-request-id") or response.headers.get("request-id")
    message = f"Request failed with status {response.status_code}"
    code: Optional[str] = None
    body: Any = None
    text = response.text
    if text:
        try:
            body = json.loads(text)
            if isinstance(body, dict):
                err = body.get("error")
                if isinstance(err, dict):
                    if isinstance(err.get("message"), str):
                        message = err["message"]
                    if isinstance(err.get("code"), str):
                        code = err["code"]
                else:
                    if isinstance(body.get("message"), str):
                        message = body["message"]
                    if isinstance(body.get("code"), str):
                        code = body["code"]
        except json.JSONDecodeError:
            message = text
    return MateAPIError(
        message,
        status=response.status_code,
        code=code,
        request_id=request_id,
        body=body,
    )


def _resolve_api_key(api_key: Optional[str]) -> str:
    resolved = api_key if api_key is not None else os.environ.get("MATE_API_KEY")
    if not resolved:
        raise MateError(
            "Missing API key. Pass api_key='sk-mate-...' or set the MATE_API_KEY environment variable."
        )
    return resolved


def _merge_headers(
    api_key: str,
    default_headers: Mapping[str, str],
    extra_headers: Optional[Mapping[str, str]],
    *,
    is_stream: bool,
    has_body: bool,
) -> Dict[str, str]:
    headers: Dict[str, str] = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "text/event-stream" if is_stream else "application/json",
        "User-Agent": f"mate-ai-python/{__version__}",
    }
    if has_body:
        headers["Content-Type"] = "application/json"
    headers.update(default_headers)
    if extra_headers:
        headers.update(extra_headers)
    return headers


class MateAI:
    """Synchronous client for the Mate AI platform."""

    def __init__(
        self,
        *,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        default_headers: Optional[Mapping[str, str]] = None,
        http_client: Optional[httpx.Client] = None,
    ) -> None:
        self._api_key = _resolve_api_key(api_key)
        self._base_url = (base_url or DEFAULT_BASE_URL).rstrip("/")
        self._timeout = timeout
        self._max_retries = max_retries
        self._default_headers: Dict[str, str] = dict(default_headers or {})
        self._owns_client = http_client is None
        self._client = http_client or httpx.Client(timeout=timeout)

        self.chat = Chat(self)
        self.models = Models(self)
        self.batches = Batches(self)

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> MateAI:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def _build_url(self, path: str) -> str:
        return f"{self._base_url}{path if path.startswith('/') else '/' + path}"

    def request(
        self,
        method: str,
        path: str,
        *,
        json_body: Optional[Mapping[str, Any]] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> Dict[str, Any]:
        url = self._build_url(path)
        effective_timeout = self._timeout if timeout is None else timeout
        effective_retries = self._max_retries if max_retries is None else max_retries
        req_headers = _merge_headers(
            self._api_key,
            self._default_headers,
            headers,
            is_stream=False,
            has_body=json_body is not None,
        )

        for attempt in range(effective_retries + 1):
            try:
                response = self._client.request(
                    method,
                    url,
                    json=dict(json_body) if json_body is not None else None,
                    headers=req_headers,
                    timeout=effective_timeout,
                )
            except httpx.TimeoutException as exc:
                if attempt < effective_retries:
                    time.sleep(_retry_delay(attempt, None))
                    continue
                raise APITimeoutError(effective_timeout) from exc
            except httpx.TransportError as exc:
                if attempt < effective_retries:
                    time.sleep(_retry_delay(attempt, None))
                    continue
                raise APIConnectionError(str(exc) or "Network request failed", cause=exc) from exc

            if response.is_success:
                if response.status_code == 204 or not response.content:
                    return {}
                data = response.json()
                if not isinstance(data, dict):
                    raise MateError("Expected JSON object response from API.")
                return data

            if attempt < effective_retries and _should_retry_status(response.status_code):
                time.sleep(_retry_delay(attempt, response.headers.get("retry-after")))
                continue
            raise _build_api_error(response)

        raise APIConnectionError("Request failed after maximum retries")

    def request_stream(
        self,
        method: str,
        path: str,
        *,
        json_body: Mapping[str, Any],
        timeout: Optional[float] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> Iterator[Dict[str, Any]]:
        url = self._build_url(path)
        effective_timeout = self._timeout if timeout is None else timeout
        req_headers = _merge_headers(
            self._api_key,
            self._default_headers,
            headers,
            is_stream=True,
            has_body=True,
        )

        def _iter() -> Iterator[Dict[str, Any]]:
            try:
                with self._client.stream(
                    method,
                    url,
                    json=dict(json_body),
                    headers=req_headers,
                    timeout=effective_timeout,
                ) as response:
                    if not response.is_success:
                        response.read()
                        raise _build_api_error(response)
                    yield from parse_sse_stream(response.iter_text())
            except httpx.TimeoutException as exc:
                raise APITimeoutError(effective_timeout) from exc
            except httpx.TransportError as exc:
                raise APIConnectionError(str(exc) or "Network request failed", cause=exc) from exc

        return _iter()


class AsyncMateAI:
    """Asynchronous client for the Mate AI platform."""

    def __init__(
        self,
        *,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        default_headers: Optional[Mapping[str, str]] = None,
        http_client: Optional[httpx.AsyncClient] = None,
    ) -> None:
        self._api_key = _resolve_api_key(api_key)
        self._base_url = (base_url or DEFAULT_BASE_URL).rstrip("/")
        self._timeout = timeout
        self._max_retries = max_retries
        self._default_headers: Dict[str, str] = dict(default_headers or {})
        self._owns_client = http_client is None
        self._client = http_client or httpx.AsyncClient(timeout=timeout)

        self.chat = AsyncChat(self)
        self.models = AsyncModels(self)
        self.batches = AsyncBatches(self)

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    async def __aenter__(self) -> AsyncMateAI:
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.aclose()

    def _build_url(self, path: str) -> str:
        return f"{self._base_url}{path if path.startswith('/') else '/' + path}"

    async def request(
        self,
        method: str,
        path: str,
        *,
        json_body: Optional[Mapping[str, Any]] = None,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> Dict[str, Any]:
        url = self._build_url(path)
        effective_timeout = self._timeout if timeout is None else timeout
        effective_retries = self._max_retries if max_retries is None else max_retries
        req_headers = _merge_headers(
            self._api_key,
            self._default_headers,
            headers,
            is_stream=False,
            has_body=json_body is not None,
        )

        for attempt in range(effective_retries + 1):
            try:
                response = await self._client.request(
                    method,
                    url,
                    json=dict(json_body) if json_body is not None else None,
                    headers=req_headers,
                    timeout=effective_timeout,
                )
            except httpx.TimeoutException as exc:
                if attempt < effective_retries:
                    await asyncio.sleep(_retry_delay(attempt, None))
                    continue
                raise APITimeoutError(effective_timeout) from exc
            except httpx.TransportError as exc:
                if attempt < effective_retries:
                    await asyncio.sleep(_retry_delay(attempt, None))
                    continue
                raise APIConnectionError(str(exc) or "Network request failed", cause=exc) from exc

            if response.is_success:
                if response.status_code == 204 or not response.content:
                    return {}
                data = response.json()
                if not isinstance(data, dict):
                    raise MateError("Expected JSON object response from API.")
                return data

            if attempt < effective_retries and _should_retry_status(response.status_code):
                await asyncio.sleep(_retry_delay(attempt, response.headers.get("retry-after")))
                continue
            raise _build_api_error(response)

        raise APIConnectionError("Request failed after maximum retries")

    async def request_stream(
        self,
        method: str,
        path: str,
        *,
        json_body: Mapping[str, Any],
        timeout: Optional[float] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> AsyncIterator[Dict[str, Any]]:
        url = self._build_url(path)
        effective_timeout = self._timeout if timeout is None else timeout
        req_headers = _merge_headers(
            self._api_key,
            self._default_headers,
            headers,
            is_stream=True,
            has_body=True,
        )

        async def _aiter() -> AsyncIterator[Dict[str, Any]]:
            try:
                async with self._client.stream(
                    method,
                    url,
                    json=dict(json_body),
                    headers=req_headers,
                    timeout=effective_timeout,
                ) as response:
                    if not response.is_success:
                        await response.aread()
                        raise _build_api_error(response)
                    async for item in aparse_sse_stream(response.aiter_text()):
                        yield item
            except httpx.TimeoutException as exc:
                raise APITimeoutError(effective_timeout) from exc
            except httpx.TransportError as exc:
                raise APIConnectionError(str(exc) or "Network request failed", cause=exc) from exc

        return _aiter()
