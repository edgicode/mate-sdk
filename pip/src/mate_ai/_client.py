from __future__ import annotations

import asyncio
import json
import os
import random
import time
from typing import Any, AsyncIterator, Dict, Iterator, Mapping, Optional

import httpx

from ._errors import MateAPIError, MateConnectionError, MateRateLimitError, MateTimeoutError
from ._version import __version__

DEFAULT_BASE_URL = "https://ai-api.edgicode.com"
RETRYABLE = {408, 409, 429, 500, 502, 503, 504}


def _parse_error(raw: str) -> Optional[dict]:
    try:
        data = json.loads(raw)
    except ValueError:
        return None
    if isinstance(data, dict):
        if isinstance(data.get("error"), dict):
            return data["error"]
        if "message" in data:
            return data
    return None


def _raise_for(response: httpx.Response, raw: str) -> None:
    body = _parse_error(raw) or {"message": raw or f"HTTP {response.status_code}"}
    rid = response.headers.get("x-request-id") or response.headers.get("request-id")
    cls = MateRateLimitError if response.status_code == 429 else MateAPIError
    raise cls(body, response.status_code, rid, raw)


def _backoff(attempt: int, retry_after: Optional[str] = None) -> float:
    if retry_after:
        try:
            s = float(retry_after)
            if s >= 0:
                return min(s, 30.0)
        except ValueError:
            pass
    return min(0.5 * 2 ** attempt + random.random() * 0.25, 10.0)


def _iter_sse(lines: Iterator[str]) -> Iterator[Dict[str, Any]]:
    data: list = []
    for line in lines:
        if line == "":
            if data:
                payload = "\n".join(data)
                data = []
                if payload != "[DONE]":
                    yield _decode_event(payload)
            continue
        if line.startswith("data:"):
            data.append(line[5:].strip())
    if data and "\n".join(data) != "[DONE]":
        yield _decode_event("\n".join(data))


def _decode_event(payload: str) -> Dict[str, Any]:
    try:
        return json.loads(payload)
    except ValueError as e:
        raise MateConnectionError("Mate sent an invalid SSE event.", body=payload) from e


class _Base:
    def __init__(self, api_key: Optional[str], base_url: Optional[str], timeout: float,
                 max_retries: int, default_headers: Optional[Mapping[str, str]]) -> None:
        key = api_key if api_key is not None else os.environ.get("MATE_API_KEY")
        if not key:
            raise ValueError("Mate API key is required. Pass api_key or set MATE_API_KEY.")
        self.api_key = key
        self.base_url = (base_url or os.environ.get("MATE_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.default_headers = dict(default_headers or {})

    def _url(self, path: str) -> str:
        return f"{self.base_url}{path if path.startswith('/') else '/' + path}"

    def _headers(self, extra: Optional[Mapping[str, str]], idempotency_key: Optional[str]) -> Dict[str, str]:
        h = dict(self.default_headers)
        h["Authorization"] = f"Bearer {self.api_key}"
        h["Content-Type"] = "application/json"
        h["User-Agent"] = f"mate-ai-python/{__version__}"
        if idempotency_key:
            h["Idempotency-Key"] = idempotency_key
        h.update(extra or {})
        return h


class MateClient(_Base):
    def __init__(self, *, api_key: Optional[str] = None, base_url: Optional[str] = None,
                 timeout: float = 60.0, max_retries: int = 2,
                 default_headers: Optional[Mapping[str, str]] = None,
                 http_client: Optional[httpx.Client] = None) -> None:
        super().__init__(api_key, base_url, timeout, max_retries, default_headers)
        self._http = http_client or httpx.Client()

    def request(self, method: str, path: str, *, json_body: Any = None,
                headers: Optional[Mapping[str, str]] = None, timeout: Optional[float] = None,
                max_retries: Optional[int] = None, idempotency_key: Optional[str] = None) -> Any:
        t = self.timeout if timeout is None else timeout
        retries = self.max_retries if max_retries is None else max_retries
        for attempt in range(retries + 1):
            try:
                r = self._http.request(method, self._url(path), json=json_body,
                                       headers=self._headers(headers, idempotency_key), timeout=t)
            except httpx.TimeoutException as e:
                if attempt < retries:
                    time.sleep(_backoff(attempt)); continue
                raise MateTimeoutError(t) from e
            except httpx.HTTPError as e:
                if attempt < retries:
                    time.sleep(_backoff(attempt)); continue
                raise MateConnectionError("Unable to connect to the Mate API.") from e
            if r.is_success:
                return r.json()
            if r.status_code in RETRYABLE and attempt < retries:
                time.sleep(_backoff(attempt, r.headers.get("retry-after"))); continue
            _raise_for(r, r.text)
        raise MateConnectionError("Unable to connect to the Mate API.")

    def stream(self, path: str, body: Any, *, headers: Optional[Mapping[str, str]] = None,
               timeout: Optional[float] = None, idempotency_key: Optional[str] = None) -> Iterator[Dict[str, Any]]:
        t = self.timeout if timeout is None else timeout
        h = self._headers({"Accept": "text/event-stream", **(headers or {})}, idempotency_key)
        try:
            with self._http.stream("POST", self._url(path), json=body, headers=h, timeout=t) as r:
                if not r.is_success:
                    r.read(); _raise_for(r, r.text)
                yield from _iter_sse(r.iter_lines())
        except httpx.TimeoutException as e:
            raise MateTimeoutError(t) from e
        except httpx.HTTPError as e:
            raise MateConnectionError("Unable to connect to Mate streaming API.") from e

    def close(self) -> None:
        self._http.close()

    def __enter__(self): return self
    def __exit__(self, *a: Any) -> None: self.close()


class AsyncMateClient(_Base):
    def __init__(self, *, api_key: Optional[str] = None, base_url: Optional[str] = None,
                 timeout: float = 60.0, max_retries: int = 2,
                 default_headers: Optional[Mapping[str, str]] = None,
                 http_client: Optional[httpx.AsyncClient] = None) -> None:
        super().__init__(api_key, base_url, timeout, max_retries, default_headers)
        self._http = http_client or httpx.AsyncClient()

    async def request(self, method: str, path: str, *, json_body: Any = None,
                      headers: Optional[Mapping[str, str]] = None, timeout: Optional[float] = None,
                      max_retries: Optional[int] = None, idempotency_key: Optional[str] = None) -> Any:
        t = self.timeout if timeout is None else timeout
        retries = self.max_retries if max_retries is None else max_retries
        for attempt in range(retries + 1):
            try:
                r = await self._http.request(method, self._url(path), json=json_body,
                                             headers=self._headers(headers, idempotency_key), timeout=t)
            except httpx.TimeoutException as e:
                if attempt < retries:
                    await asyncio.sleep(_backoff(attempt)); continue
                raise MateTimeoutError(t) from e
            except httpx.HTTPError as e:
                if attempt < retries:
                    await asyncio.sleep(_backoff(attempt)); continue
                raise MateConnectionError("Unable to connect to the Mate API.") from e
            if r.is_success:
                return r.json()
            if r.status_code in RETRYABLE and attempt < retries:
                await asyncio.sleep(_backoff(attempt, r.headers.get("retry-after"))); continue
            _raise_for(r, r.text)
        raise MateConnectionError("Unable to connect to the Mate API.")

    async def stream(self, path: str, body: Any, *, headers: Optional[Mapping[str, str]] = None,
                     timeout: Optional[float] = None, idempotency_key: Optional[str] = None) -> AsyncIterator[Dict[str, Any]]:
        t = self.timeout if timeout is None else timeout
        h = self._headers({"Accept": "text/event-stream", **(headers or {})}, idempotency_key)
        try:
            async with self._http.stream("POST", self._url(path), json=body, headers=h, timeout=t) as r:
                if not r.is_success:
                    await r.aread(); _raise_for(r, r.text)
                lines = [line async for line in r.aiter_lines()]
                for event in _iter_sse(iter(lines)):
                    yield event
        except httpx.TimeoutException as e:
            raise MateTimeoutError(t) from e
        except httpx.HTTPError as e:
            raise MateConnectionError("Unable to connect to Mate streaming API.") from e

    async def close(self) -> None:
        await self._http.aclose()

    async def __aenter__(self): return self
    async def __aexit__(self, *a: Any) -> None: await self.close()
