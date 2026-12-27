from __future__ import annotations

from typing import (
    TYPE_CHECKING,
    Any,
    AsyncIterator,
    Dict,
    Iterator,
    Literal,
    Mapping,
    Optional,
    Sequence,
    Union,
    overload,
)

if TYPE_CHECKING:
    from .._client import AsyncMateAI, MateAI


class ChatCompletions:
    def __init__(self, client: MateAI) -> None:
        self._client = client

    @overload
    def create(
        self,
        *,
        model: str,
        messages: Sequence[Mapping[str, Any]],
        stream: Literal[False] = False,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        headers: Optional[Mapping[str, str]] = None,
        **extra: Any,
    ) -> Dict[str, Any]: ...

    @overload
    def create(
        self,
        *,
        model: str,
        messages: Sequence[Mapping[str, Any]],
        stream: Literal[True],
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        headers: Optional[Mapping[str, str]] = None,
        **extra: Any,
    ) -> Iterator[Dict[str, Any]]: ...

    def create(
        self,
        *,
        model: str,
        messages: Sequence[Mapping[str, Any]],
        stream: bool = False,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        headers: Optional[Mapping[str, str]] = None,
        **extra: Any,
    ) -> Union[Dict[str, Any], Iterator[Dict[str, Any]]]:
        body: Dict[str, Any] = {
            "model": model,
            "messages": list(messages),
            **extra,
        }
        if stream:
            body["stream"] = True
            return self._client.request_stream(
                "POST",
                "/v1/chat/completions",
                json_body=body,
                timeout=timeout,
                headers=headers,
            )
        return self._client.request(
            "POST",
            "/v1/chat/completions",
            json_body=body,
            timeout=timeout,
            max_retries=max_retries,
            headers=headers,
        )


class Chat:
    def __init__(self, client: MateAI) -> None:
        self.completions = ChatCompletions(client)


class AsyncChatCompletions:
    def __init__(self, client: AsyncMateAI) -> None:
        self._client = client

    @overload
    async def create(
        self,
        *,
        model: str,
        messages: Sequence[Mapping[str, Any]],
        stream: Literal[False] = False,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        headers: Optional[Mapping[str, str]] = None,
        **extra: Any,
    ) -> Dict[str, Any]: ...

    @overload
    async def create(
        self,
        *,
        model: str,
        messages: Sequence[Mapping[str, Any]],
        stream: Literal[True],
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        headers: Optional[Mapping[str, str]] = None,
        **extra: Any,
    ) -> AsyncIterator[Dict[str, Any]]: ...

    async def create(
        self,
        *,
        model: str,
        messages: Sequence[Mapping[str, Any]],
        stream: bool = False,
        timeout: Optional[float] = None,
        max_retries: Optional[int] = None,
        headers: Optional[Mapping[str, str]] = None,
        **extra: Any,
    ) -> Union[Dict[str, Any], AsyncIterator[Dict[str, Any]]]:
        body: Dict[str, Any] = {
            "model": model,
            "messages": list(messages),
            **extra,
        }
        if stream:
            body["stream"] = True
            return await self._client.request_stream(
                "POST",
                "/v1/chat/completions",
                json_body=body,
                timeout=timeout,
                headers=headers,
            )
        return await self._client.request(
            "POST",
            "/v1/chat/completions",
            json_body=body,
            timeout=timeout,
            max_retries=max_retries,
            headers=headers,
        )


class AsyncChat:
    def __init__(self, client: AsyncMateAI) -> None:
        self.completions = AsyncChatCompletions(client)
