"""ONE live HasData call. Runs only with HASDATA_LIVE=1 and HASDATA_API_KEY set; spends about 5-10 credits.

    HASDATA_LIVE=1 HASDATA_API_KEY=... pytest tests/live -s

It prints what the response actually contained, so the normaliser's field mapping can be confirmed.
"""

from __future__ import annotations

import os

import pytest

from integrations.hasdata_mcp import HasDataMCPClient
from research_engine.normalize import normalize_trending
from research_engine.source import REQUIRED_TOOLS, TOOL_TRENDING

pytestmark = pytest.mark.skipif(
    os.environ.get("HASDATA_LIVE") != "1" or not os.environ.get("HASDATA_API_KEY"),
    reason="live HasData test: set HASDATA_LIVE=1 and HASDATA_API_KEY (spends credits)",
)


def test_trending_live() -> None:
    url = os.environ.get("HASDATA_MCP_URL", "https://mcp.hasdata.com/mcp?apis=instagram")
    client = HasDataMCPClient(url, os.environ["HASDATA_API_KEY"])
    assert client.list_tools() >= REQUIRED_TOOLS
    result = client.call(TOOL_TRENDING, {})  # raises HasDataAuthError on a rejected key
    print("top-level keys:", sorted(result.data) if isinstance(result.data, dict) else type(result.data).__name__)
    keywords = normalize_trending(result.data)
    print(f"normalised {len(keywords)} trending keywords; first 5:", [k.keyword for k in keywords[:5]])
    assert result.error_field is None
    assert keywords, "response parsed but no keywords found: the trending mapping needs updating"
