import json
from typing import Any, AsyncIterator, Dict, Iterator, List, Optional, Tuple, Union

from ._errors import MateError

_DONE = object()


def _parse_event(raw_event: str) -> Union[Dict[str, Any], object, None]:
    data_lines: List[str] = []
    for line in raw_event.splitlines():
        if not line or line.startswith(":"):
            continue
        if line.startswith("data:"):
            data_lines.append(line[5:].lstrip(" "))
    if not data_lines:
        return None
    data = "\n".join(data_lines)
    if data == "[DONE]":
        return _DONE
    try:
        parsed = json.loads(data)
    except json.JSONDecodeError as exc:
        raise MateError(f"Failed to parse SSE JSON chunk: {exc}") from exc
    if not isinstance(parsed, dict):
        raise MateError("Expected SSE JSON chunk to be an object.")
    return parsed


def _split_events(buffer: str) -> Tuple[List[str], str]:
    normalized = buffer.replace("\r\n", "\n")
    parts = normalized.split("\n\n")
    return parts[:-1], parts[-1]


def parse_sse_stream(chunks: Iterator[str]) -> Iterator[Dict[str, Any]]:
    buffer = ""
    for chunk in chunks:
        if not chunk:
            continue
        buffer += chunk
        events, buffer = _split_events(buffer)
        for raw_event in events:
            parsed: Optional[Union[Dict[str, Any], object]] = _parse_event(raw_event)
            if parsed is _DONE:
                return
            if isinstance(parsed, dict):
                yield parsed
    if buffer.strip():
        parsed = _parse_event(buffer)
        if parsed is not _DONE and isinstance(parsed, dict):
            yield parsed


async def aparse_sse_stream(chunks: AsyncIterator[str]) -> AsyncIterator[Dict[str, Any]]:
    buffer = ""
    async for chunk in chunks:
        if not chunk:
            continue
        buffer += chunk
        events, buffer = _split_events(buffer)
        for raw_event in events:
            parsed: Optional[Union[Dict[str, Any], object]] = _parse_event(raw_event)
            if parsed is _DONE:
                return
            if isinstance(parsed, dict):
                yield parsed
    if buffer.strip():
        parsed = _parse_event(buffer)
        if parsed is not _DONE and isinstance(parsed, dict):
            yield parsed
