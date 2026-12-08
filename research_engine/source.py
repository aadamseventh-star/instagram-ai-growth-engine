"""The research provider interface and the HasData tools the research run uses."""

from __future__ import annotations

from typing import Any, Protocol

from integrations.hasdata_mcp import ToolResult

# Tool names as listed by HasData's MCP server (tools/list, confirmed 2026-12-08).
TOOL_ACCOUNT_REELS = "hasdata_instagram_reels_getInstagramReels"
TOOL_POPULAR_REELS = "hasdata_instagram_popular_getInstagramPopular"
TOOL_TRENDING = "hasdata_instagram_trending_getInstagramTrending"
REQUIRED_TOOLS = frozenset({TOOL_ACCOUNT_REELS, TOOL_POPULAR_REELS, TOOL_TRENDING})

ACCOUNT_REELS_LIMIT = 12  # the tool's documented maximum per page


class InstagramResearchSource(Protocol):
    """Anything that can answer HasData-shaped tool calls: the MCP client, or a test double."""

    provider: str

    def list_tools(self) -> set[str]: ...

    def call(self, tool: str, arguments: dict[str, Any]) -> ToolResult: ...
