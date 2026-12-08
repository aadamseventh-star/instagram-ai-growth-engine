# HasData fixtures — SYNTHETIC

These files are **hand-written**, not recorded HasData responses. No authenticated HasData call has
succeeded yet (the API key was rejected with 401), so the real JSON layout is unconfirmed.

They follow what HasData's MCP `tools/list` descriptions state each tool returns (field names in camelCase,
e.g. `nextPageToken`, `shortcode`, `postsCount`), and they deliberately omit some metrics to test that missing
values stay `NULL`. The numbers are made up and must never be shown as research data.

Replace them with recorded responses (`scripts/record_hasdata_fixture.py`) once a key works.
