"""Client for HasData's hosted Instagram MCP server (official ``mcp`` SDK, streamable HTTP).

Confirmed by live calls on 2026-12-08: the server lists its tools without a key and requires the HasData API
key in the ``x-api-key`` header to call one. A failed call comes back as an MCP tool error whose text reads
``HasData API error: <status> <reason> — <body>``; that status is mapped to the exceptions below.

The client is synchronous (one short MCP session per call) because the callers are Celery tasks and the
research run makes at most a few dozen calls a day.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

import anyio
import httpx2
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

PROVIDER = "hasdata"
API_KEY_HEADER = "x-api-key"
_STATUS_RE = re.compile(r"HasData API error:\s*(\d{3})")


class HasDataError(RuntimeError):
    """A call that did not return usable data. ``status`` is HasData's HTTP status when it reported one."""

    retryable = False

    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status


class HasDataAuthError(HasDataError):
    """401/403: the API key is missing, wrong or lacks access. Retrying will not help."""


class HasDataCreditsError(HasDataError):
    """402: the HasData account has no credits left."""


class HasDataRateLimitError(HasDataError):
    retryable = True


class HasDataUnavailableError(HasDataError):
    """5xx, timeouts and connection failures."""

    retryable = True


@dataclass(frozen=True)
class ToolResult:
    tool: str
    arguments: dict[str, Any]
    data: Any  # parsed JSON from the tool's text content, or None when it was not JSON
    text: str

    @property
    def error_field(self) -> str | None:
        """HasData documents an ``error`` field "instead of reels/posts" for unknown or private handles."""
        if isinstance(self.data, dict):
            err = self.data.get("error")
            if err:
                return str(err)
        return None


def classify_error(text: str) -> HasDataError:
    match = _STATUS_RE.search(text)
    status = int(match.group(1)) if match else None
    message = text.strip()[:1000] or "HasData tool returned an error without a message"
    if status in (401, 403):
        return HasDataAuthError(message, status)
    if status == 402:
        return HasDataCreditsError(message, status)
    if status == 429:
        return HasDataRateLimitError(message, status)
    if status is not None and status >= 500:
        return HasDataUnavailableError(message, status)
    return HasDataError(message, status)


def _first_leaf(exc: BaseException) -> BaseException:
    while isinstance(exc, BaseExceptionGroup) and exc.exceptions:
        exc = exc.exceptions[0]
    return exc


def parse_text(text: str) -> Any:
    try:
        return json.loads(text)
    except (json.JSONDecodeError, ValueError):
        return None


class HasDataMCPClient:
    provider = PROVIDER

    def __init__(self, url: str, api_key: str, timeout: float = 90.0) -> None:
        if not api_key:
            raise HasDataAuthError("HASDATA_API_KEY is not configured")
        self._url = url
        self._api_key = api_key
        self._timeout = timeout

    async def _with_session(self, fn: Any) -> Any:
        headers = {API_KEY_HEADER: self._api_key}
        async with (
            httpx2.AsyncClient(headers=headers, timeout=self._timeout) as http,
            streamable_http_client(self._url, http_client=http) as (read, write),
            ClientSession(read, write) as session,
        ):
            await session.initialize()
            return await fn(session)

    def _run(self, fn: Any) -> Any:
        try:
            return anyio.run(self._with_session, fn)
        except BaseException as exc:  # the SDK's task groups wrap failures in exception groups
            leaf = _first_leaf(exc)
            if isinstance(leaf, HasDataError):
                raise leaf from exc
            if isinstance(leaf, (httpx2.TimeoutException, httpx2.TransportError, OSError, TimeoutError)):
                raise HasDataUnavailableError(f"HasData MCP unreachable: {leaf!r}") from exc
            if isinstance(leaf, httpx2.HTTPStatusError):
                raise classify_error(f"HasData API error: {leaf.response.status_code}") from exc
            raise

    def list_tools(self) -> set[str]:
        async def fn(session: ClientSession) -> set[str]:
            return {t.name for t in (await session.list_tools()).tools}

        result: set[str] = self._run(fn)
        return result

    def call(self, tool: str, arguments: dict[str, Any]) -> ToolResult:
        async def fn(session: ClientSession) -> ToolResult:
            res = await session.call_tool(tool, arguments)
            text = "\n".join(getattr(c, "text", "") for c in res.content)
            if res.is_error:
                raise classify_error(text)
            data = res.structured_content if res.structured_content is not None else parse_text(text)
            return ToolResult(tool=tool, arguments=dict(arguments), data=data, text=text)

        result: ToolResult = self._run(fn)
        return result
