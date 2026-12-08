# Implementation plan

Each stage ends with: code merged on a stage branch, tests run (results reported honestly, including
failures), docs updated, and a list of credentials needed for the next stage. No stage claims a live
integration works unless a live call was made and its result recorded.

Legend: ✅ done · 🔜 next · ⏳ later

---

## Stage 1 — Repository inspection, architecture, foundation ✅

**Findings:** `aadamseventh-star/aadam-seventh-video-studio` was empty (no commits). A second repository,
`aadam-seventh-video-studio1`, is also empty and is not used.

**Delivered**
- `docs/ARCHITECTURE.md`, `docs/IMPLEMENTATION_PLAN.md`, `docs/CREDENTIALS.md`, `docs/CONTENT_POLICY.md`
- Repository skeleton with the requested top-level directories; Python project (`pyproject.toml`)
- `backend/core/config.py` — typed settings; safe defaults (development mode ceiling, no budget ⇒ no spend)
- `backend/core/logging.py` — structured JSON logging with secret redaction
- `backend/domain/content_state.py` — Reel lifecycle state machine
- `backend/domain/pillars.py` + `config/pillars.yaml` — five content pillars and sub-topics
- `backend/domain/budget.py` — spend guard (refuses paid calls without limits/credentials)
- `publishing/policy.py` — publish gate implementing the three operating modes and kill switch
- Unit tests for all of the above; GitHub Actions CI (ruff + pytest)

**Credentials needed:** none.

---

## Stage 2 — Backend, database, dashboard shell ✅

- Docker Compose: postgres, redis, api, worker-default, worker-video, beat, frontend, caddy
- SQLAlchemy 2 models for every table in ARCHITECTURE §6; Alembic initial migration
- FastAPI app: health, owner auth (argon2id, session cookie, CSRF), settings/controls endpoints
  (mode, kill switch, pause, daily target, timezone, pillars, slots) with audit log
- Celery app skeleton + `scheduler.tick` + `job_runs` idempotency (no external calls yet)
- Next.js dashboard: layout, auth, all 12 pages with real data where it exists and explicit empty states
  ("No data yet — integration not connected") where it does not; no mock numbers
- Tests: API tests against real Postgres in CI (service container), Playwright smoke test of the dashboard

**Acceptance:** `docker compose up` gives a working dashboard; kill switch and mode changes persist across
restarts and appear in the audit log.
**Credentials needed:** none (local). A domain name if deploying publicly.

**Result (2026-12-08):**
- 94 Python tests pass (unit, plus integration against real Postgres 16 and Redis 7). Ruff, mypy (strict) and
  `alembic check` are clean; the frontend passes lint, tsc and `next build`.
- `docker compose up`: all 9 services start and the API is healthy behind Caddy. The beat → worker →
  `scheduler.tick` loop runs every minute.
- The Playwright smoke test passed through Caddy: login, all 12 pages, emergency stop and release, no console
  errors.
- The kill switch, mode, settings and session survived `docker compose restart`, and the audit log records each
  change.

Known gaps:
- In the build sandbox the Debian mirror is blocked by network policy. There the backend image was built
  without the FFmpeg layer; the committed Dockerfile installs it, and the CI `docker` job builds it unmodified.
  FFmpeg is first used in Stage 5.
- The dashboard's TypeScript types are written by hand rather than generated from OpenAPI.
- Video download from the dashboard arrives with storage in Stage 5.

## Stage 3 — HasData research integration 🟡 (built; live verification blocked by the API key)

- MCP client to HasData Instagram MCP; runtime tool discovery; adapter + response normalisers
- Research cache, credit budget, seed accounts/hashtags per pillar (dashboard-editable)
- `research_observations` population; Research intelligence page
- Tests: recorded-fixture unit tests; one **live** smoke test gated by `HASDATA_API_KEY`, reported verbatim
**Credentials:** `HASDATA_API_KEY`, monthly research credit limit.

**Result (2026-12-08):**
- Built:
  - MCP client with error classification and runtime tool discovery
  - response cache with per-source TTLs
  - credit reservation in the cost ledger: committed on success, released on failure, refused with no limit
  - normalisers that copy metrics only when present
  - research seeds (accounts and keywords per pillar), editable from the Research page
  - `research.run` job, scheduled daily or started from the dashboard
  - migration 0002
- Tests: 128 pass (unit tests, plus integration tests against Postgres using a fake source and synthetic,
  labelled fixtures). The live test is skipped by default.
- End-to-end on real infrastructure: the dashboard queued a run, the scheduler dispatched it and the worker
  called HasData. HasData answered **401 "Invalid api key"**. The reserved credits were released (0 charged),
  the integration shows the error, and the job is marked failed without retrying.
- **Not verified:** a successful call. That means the exact response keys, real observations and the credit
  cost per call are still unconfirmed. To finish: fix the key, run `pytest tests/live -s` and
  `scripts/record_hasdata_fixture.py`, and adjust the normaliser's candidate keys if needed.
- Also fixed: Settings "Saved" confirmations were lost after a change (forms remount on reload), and the
  smoke test treated red status badges as page errors.

## Stage 4 — AI agents: topics, fact-checking, scripting ⏳

- Anthropic client wrapper (model per agent, structured outputs, refusal fallback, caching, cost ledger)
- Topic scoring (15 candidates, transparent weights, diversity selection)
- Fact-checking with web search + citation records; claim traceability check
- Scriptwriter producing script, voiceover, storyboard, on-screen text, visual prompts, sound notes,
  caption, hashtags, cover title; style linter for AI-sounding phrasing
- Tests: schema/unit tests with recorded responses; live evaluation on a small set, with cost reported
**Credentials:** `ANTHROPIC_API_KEY`, monthly LLM budget.

## Stage 5 — Video generation adapters and FFmpeg assembly ⏳

- Provider interfaces + registry; local motion-graphics/diagram renderer; subtitle renderer
- Owner chooses providers (TTS, video gen, image gen, stock, music) after a costed bake-off
- FFmpeg assembly pipeline, LUT grading, loudness normalisation, cover export
- QC module (all checks in ARCHITECTURE §11)
- Tests: golden-file tests on locally rendered videos; ffprobe-verified outputs; QC rejects deliberately broken inputs
**Credentials:** keys for chosen providers; R2 bucket + keys; per-video budget.

## Stage 6 — Meta authentication and publishing ⏳

- Meta app setup guide; OAuth flow; token encryption + refresh
- Container creation, status polling, publish, permalink, idempotency + reconciliation
- `content_publishing_limit` quota check; publishing history page
- Tests: mocked Graph API contract tests; **live** read-only checks in TEST mode (token, scopes, quota)
**Credentials:** Meta app ID/secret, Instagram professional (Creator) account, redirect URI on HTTPS.

## Stage 7 — Analytics and optimisation ⏳

- Insights snapshots, account snapshots, derived metrics with availability rules
- Comparison views; weekly weight update with shrinkage, caps and exploration
- Weekly and monthly reports
**Credentials:** insights scope on the Meta token.

## Stage 8 — Scheduler, automation, cost controls ⏳

- Full daily/weekly/monthly workflows wired through the tick dispatcher
- Cost reservation protocol on every paid call; budget pages; alerts (email/webhook) on failures and limits
- Restart-recovery reconciler; kill switch revokes queued tasks
**Credentials:** optional SMTP or webhook URL for alerts.

## Stage 9 — Hardening, tests, documentation ⏳

- Coverage of critical paths, load test of the tick, security review, dependency audit
- `docs/SETUP.md`, `docs/DEPLOYMENT.md`, `docs/SECURITY.md`, `docs/BACKUP_AND_RECOVERY.md`, API docs

## Stage 10 — End-to-end test in TEST mode ⏳

- Full day run in TEST mode on the real account: research → 5 Reels → QC → held (not published)
- Owner reviews outputs; a single supervised publish of one approved Reel
- Only then may the owner raise `OPERATING_MODE_CEILING` and activate AUTONOMOUS in the dashboard
