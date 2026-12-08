"""Record one real HasData tool response as a test fixture (spends credits for one call).

    HASDATA_API_KEY=... python scripts/record_hasdata_fixture.py reels natgeo
    HASDATA_API_KEY=... python scripts/record_hasdata_fixture.py popular "black holes"
    HASDATA_API_KEY=... python scripts/record_hasdata_fixture.py trending

Writes tests/fixtures/hasdata/recorded_<kind>.json (public data only) and prints the keys found per item,
so the candidate keys in research_engine/normalize.py can be confirmed or corrected.
"""

from __future__ import annotations

import json
import os
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from integrations.hasdata_mcp import HasDataMCPClient  # noqa: E402
from research_engine.normalize import find_items, normalize_reels  # noqa: E402
from research_engine.source import TOOL_ACCOUNT_REELS, TOOL_POPULAR_REELS, TOOL_TRENDING  # noqa: E402

KINDS = {
    "reels": (TOOL_ACCOUNT_REELS, lambda v: {"handle": v, "limit": 12}),
    "popular": (TOOL_POPULAR_REELS, lambda v: {"keyword": v}),
    "trending": (TOOL_TRENDING, lambda v: {}),
}


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in KINDS:
        print(__doc__)
        return 2
    kind = sys.argv[1]
    tool, args = KINDS[kind]
    arguments = args(sys.argv[2] if len(sys.argv) > 2 else "")
    client = HasDataMCPClient(os.environ.get("HASDATA_MCP_URL", "https://mcp.hasdata.com/mcp?apis=instagram"),
                              os.environ["HASDATA_API_KEY"])
    result = client.call(tool, arguments)
    record = {"_recorded": {"tool": tool, "arguments": arguments, "at": datetime.now(UTC).isoformat()},
              "response": result.data if result.data is not None else result.text}
    out = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "hasdata" / f"recorded_{kind}.json"
    out.write_text(json.dumps(record, indent=2, ensure_ascii=False))
    print("wrote", out)
    if isinstance(result.data, dict):
        print("top-level keys:", sorted(result.data))
    items = find_items(result.data)
    print("item keys:", Counter(k for i in items for k in i).most_common())
    if kind != "trending":
        reels = normalize_reels(result.data)
        print("normalised fields found:", Counter(k for r in reels for k in r.found_keys))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
