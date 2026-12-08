# research_engine (Stage 3)

Research collection, caching, credit budgeting and normalisation into `research_observations`.
See docs/ARCHITECTURE.md §9.

| Module | Role |
|---|---|
| `source.py` | `InstagramResearchSource` interface and the HasData tool names used |
| `cache.py` | request fingerprint → `research_sources` with a TTL; fresh responses are reused |
| `credits.py` | reserve / commit / release research credits in `cost_ledger` against the monthly limit |
| `normalize.py` | HasData responses → reels and trending keywords; metrics copied only when present |
| `runner.py` | one research run: trending, then seeds by priority; stops on limit, kill switch or bad key |
| `jobs.py` | the `research.run` scheduler job |

Fixtures in `tests/fixtures/hasdata/` are synthetic until a key works; record real ones with
`scripts/record_hasdata_fixture.py`.
