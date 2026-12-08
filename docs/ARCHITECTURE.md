# Architecture — Autonomous Instagram Growth Engine

Status: **Stage 1 (design), approved for implementation.** This document is the source of truth for
how the system is built. Anything marked **VERIFY** depends on a third-party API detail that must be
re-confirmed against live documentation or a live call in the stage that implements it; it is not to be
treated as fact until then.

---

## 1. Goals and non-goals

**Goals**

- Up to 5 original English-language Reels per day across five content pillars, produced end to end:
  research → topic selection → fact-check → script → assets → assembly → QC → schedule → publish → analytics.
- Fully unattended operation once credentials, budgets and policies are configured.
- Learning loop: real account performance adjusts topic selection and script style, carefully.
- Safety first: nothing is published unless every gate passes; an owner can stop everything instantly.

**Non-goals (explicitly excluded, by policy)**

- No browser automation of Instagram, password sharing, cookie reuse or private/unofficial endpoints.
- No fake engagement, follow/unfollow automation, auto-commenting or unsolicited DMs.
- No reuse of competitor videos, audio or captions. Research informs *patterns*, never copies.
- No invented metrics, trends, quotes, studies or statistics anywhere in the system.
- No promise of virality or follower growth. The dashboard reports outcomes; it does not forecast them.

---

## 2. System context

```mermaid
flowchart LR
  Owner((Owner)) -->|HTTPS| Dash[Next.js dashboard]
  Dash -->|REST/JSON| API[FastAPI backend]
  API <--> PG[(PostgreSQL<br/>source of truth)]
  API --> Redis[(Redis<br/>broker + locks)]
  Beat[Celery beat<br/>1-minute tick] --> Redis
  Redis --> WDef[Worker: default queue<br/>research, LLM, publish, analytics]
  Redis --> WVid[Worker: video queue<br/>FFmpeg, low concurrency]
  WDef <--> PG
  WVid <--> PG
  WDef -->|MCP over HTTPS| HasData[HasData Instagram MCP]
  WDef -->|Messages API| Anthropic[Anthropic API]
  WVid -->|adapters| Gen[Video / image / TTS / stock / music providers]
  WVid --> R2[(Cloudflare R2<br/>S3-compatible media)]
  WDef -->|Graph API| Meta[Instagram Platform API]
  Meta -->|fetches video_url| R2
```

### Runtime processes

| Process | Purpose | Scaling |
|---|---|---|
| `api` | FastAPI: dashboard API, OAuth callback, health checks | 1–2 replicas |
| `worker-default` | Research, LLM agents, publishing, analytics, reports | concurrency 4 |
| `worker-video` | Asset generation polling, FFmpeg assembly, QC media probes | concurrency 1–2 (CPU-bound) |
| `beat` | Fires `scheduler.tick` every 60 s. Exactly one instance. | 1 |
| `frontend` | Next.js dashboard | 1 |
| `postgres`, `redis` | State and broker | managed or containerised |
| `caddy` | TLS termination + reverse proxy | 1 |

---

## 3. Repository layout

The top-level directories requested in the brief are kept exactly. Each Python directory is an
importable top-level package of a single Python project (`pyproject.toml` at the repo root), so every
module can be imported by its directory name (`from publishing.policy import evaluate_publish`).

```
backend/          FastAPI app, API routers, core config/logging/security, domain types
  core/           settings, logging, security helpers
  domain/         pure domain logic: content state machine, pillars, budget guard
  api/            (Stage 2) routers per dashboard page
database/         (Stage 2) SQLAlchemy models, session, Alembic migrations
agents/           (Stage 4) LLM agents: topic scoring, fact-check, scriptwriting, analysis
integrations/     (Stages 3–6) external clients: anthropic, hasdata_mcp, meta, storage, providers
research_engine/  (Stage 3) research collection, normalisation, cache, observation DB writes
video_engine/     (Stage 5) provider adapters, storyboard renderer, FFmpeg assembly, QC probes
publishing/       publish policy gate (Stage 1), Meta publishing workflow (Stage 6)
analytics/        (Stage 7) insights ingestion, derived metrics, weekly/monthly analysis
scheduler/        (Stage 8) Celery app, tick dispatcher, job records, cost controls wiring
config/           declarative config: content pillars, scoring defaults, QC thresholds
frontend/         (Stage 2) Next.js + TypeScript dashboard
tests/            unit/, integration/ (needs Postgres/Redis), e2e/ (Stage 10)
docker/           Dockerfiles, Caddyfile
scripts/          operational scripts: bootstrap, backup, restore, smoke tests
docs/             this document, plan, credentials, compliance, runbooks
```

---

## 4. Operating modes and the publishing gate

Three modes, as required. The **effective mode** is the lower of:

1. the mode the owner selects in the dashboard (stored in the database), and
2. `OPERATING_MODE_CEILING`, an environment variable set at deploy time.

Both default to `development`. Raising the ceiling requires a redeploy; raising the selected mode
requires a logged-in owner action, which is recorded in the audit log. Autonomous mode additionally
requires a recorded owner activation timestamp, so it can never become active by configuration alone.

| | DEVELOPMENT | TEST | AUTONOMOUS |
|---|---|---|---|
| Research / scripting / production | yes (within budget) | yes (within budget) | yes (within budget) |
| Calls to Meta publishing endpoints | **never** | read-only validation only (token, scopes, quota) | yes, after the gate passes |
| Outcome for a QC-passed Reel | stays `qc_passed` | `held` (awaits manual review in dashboard) | `scheduled` → `published` |

**Publish gate** (`publishing/policy.py`, implemented in Stage 1, pure and fully unit-tested).
It returns *every* failing reason, not just the first, so the dashboard can show why something is held:

- effective mode is `autonomous` and the owner activation is recorded
- kill switch is not engaged; publishing is not paused; automation is running
- content is in `scheduled` status, has not already been published, and is not a near-duplicate
- QC passed, fact-check passed, every asset has a licence record, caption valid
- media URL is HTTPS
- Instagram account is connected, the token is not expired, and all required scopes are granted
- **quota is known** from the account's `content_publishing_limit` response and not exhausted —
  unknown quota blocks publishing; the system never assumes a number.

The gate is evaluated again immediately before each Graph API write (container creation and
`media_publish`), not just at scheduling time, so a kill switch or pause applied mid-flight takes effect.

**Emergency stop**: one dashboard action sets `kill_switch_engaged=true` in Postgres *and* a Redis key.
Workers check the Redis key before every external write and paid call (cheap), and the database value is
authoritative after restarts. It also revokes queued Celery tasks for publishing and generation.

---

## 5. Content lifecycle (state machine)

Implemented in `backend/domain/content_state.py`. Every transition is validated and written to
`content_events` (append-only) with actor, reason and timestamp.

```mermaid
stateDiagram-v2
  [*] --> planned
  planned --> researching
  researching --> fact_checking
  fact_checking --> scripting
  fact_checking --> rejected : unsupported claims
  scripting --> producing
  producing --> assembling
  producing --> production_failed
  assembling --> quality_check
  assembling --> production_failed
  quality_check --> qc_passed
  quality_check --> qc_failed
  qc_failed --> producing : bounded retry (budget permitting)
  production_failed --> producing : bounded retry
  qc_passed --> held : TEST mode / manual review
  qc_passed --> scheduled : AUTONOMOUS mode
  held --> scheduled : owner approves
  scheduled --> publishing
  publishing --> published
  publishing --> publish_failed
  publish_failed --> scheduled : retry with idempotency check
  published --> [*]
```

Any non-terminal state may also go to `cancelled` (owner action or kill switch). Terminal states:
`published`, `rejected`, `cancelled`.

---

## 6. Data model (PostgreSQL)

All tables have `id` (UUID v7, time-ordered), `created_at`, `updated_at`. Money is `NUMERIC(12,4)` USD.
Metric columns are nullable: **NULL means "not available"**, never zero.

| Table | Key columns | Notes |
|---|---|---|
| `app_settings` | singleton: selected_mode, autonomous_activated_at/by, kill_switch, publishing_paused, automation_running, timezone, daily_target, enabled_pillars | dashboard-editable |
| `publishing_slots` | local_time, weekday_mask, enabled, position | 5 defaults, timezone from settings |
| `audit_log` | actor, action, before, after, ip | every control change |
| `research_sources` | source_type, request_fingerprint, response_json, fetched_at, credits_used, ttl | raw cache of HasData calls |
| `research_observations` | source_url, research_date, topic, hook, metrics (views/likes/comments, nullable), category, pillar, observed_pattern, confidence, source_id | exactly the fields required by the brief |
| `topic_candidates` | plan_date, title, pillar, sub_topic, rationale, evidence_observation_ids[] | 15 per day |
| `topic_scores` | candidate_id, weights_version, per-dimension scores (8), total, explanation | transparent scoring |
| `scoring_weights` | version, weights_json, reason, created_by (`system`/`owner`) | learned + manual |
| `daily_plans` | plan_date, selected candidate ids, slot assignments | |
| `content_items` | content_key (unique, idempotency), pillar, topic, status, slot_at, plan_id, duration_s | the Reel |
| `content_events` | content_id, from_status, to_status, actor, reason | append-only |
| `fact_claims` | content_id, claim_text, claim_type (stat/date/quote/general), verdict (supported/disputed/unsupported), notes | |
| `citations` | claim_id, url, publisher, title, published_at, accessed_at, quoted_excerpt, source_tier (primary/reputable/other) | |
| `scripts` | content_id, version, hook, voiceover, caption, hashtags[], cover_title, cta, sound_notes, model, prompt_hash | versioned |
| `storyboard_scenes` | script_id, index, start_s, end_s, narration, on_screen_text, visual_prompt, asset_strategy | |
| `assets` | content_id, scene_id, kind, provider, storage_key, sha256, duration_s, width, height, licence_id | |
| `asset_licences` | provider, licence_type, licence_url, proof (receipt/terms snapshot), attribution_required, commercial_use_ok | no licence → QC fail |
| `render_jobs` | content_id, attempt, ffmpeg_cmd_hash, output_key, status, logs_key | |
| `qc_reports` | content_id, render_job_id, passed, checks_json (each check: name, passed, measured, threshold) | |
| `publish_attempts` | content_id, attempt, container_id, container_status, ig_media_id, error_code, error_subcode, response_json | |
| `published_media` | content_id (unique), ig_media_id (unique), permalink, published_at | duplicate guard |
| `insight_snapshots` | published_media_id, captured_at, age_hours, metric_name, value (nullable), available | long format: new metrics need no migration |
| `account_snapshots` | captured_at, followers_count, media_count | follower growth |
| `cost_ledger` | provider, category (llm/research/video/image/tts/stock/music), content_id, units, unit_cost, amount, status (reserved/committed/released), external_ref | |
| `budgets` | period (month), monthly_limit, per_video_limit | NULL limit ⇒ paid calls refused |
| `integrations` | provider, status, encrypted_credentials, scopes, expires_at, last_checked_at, last_error | tokens encrypted at rest |
| `job_runs` | job_type, idempotency_key (unique), status, attempts, started_at, finished_at, error, payload | survives restarts |
| `reports` | kind (weekly/monthly), period, body_md, data_json | |

Migrations: Alembic, one revision per stage; never edit an applied revision.

---

## 7. Scheduling and job durability

- **Single source of truth is Postgres.** Celery is the execution mechanism, not the record.
- `beat` fires `scheduler.tick` every 60 s. The tick reads `app_settings` + `publishing_slots` (so timezone
  and slot changes in the dashboard take effect within a minute, no restart) and enqueues due work.
- Every enqueue first inserts a `job_runs` row with a deterministic `idempotency_key`
  (e.g. `daily_plan:2026-12-09`, `produce:<content_key>`, `publish:<content_key>`,
  `insights:<media_id>:24h`). The unique constraint makes duplicate enqueues no-ops.
- Celery config: `acks_late=True`, `task_reject_on_worker_lost=True`, bounded retries with exponential
  backoff + jitter, Redis visibility timeout above the longest task. On startup a reconciler re-enqueues
  `job_runs` stuck in `queued`/`running` beyond their lease.
- Redis locks (`SET NX PX`) guard single-flight sections (one publish per account at a time).

**Default daily timeline** (Asia/Kolkata, all configurable; slot times are placeholders to be tuned by
analytics, not claims about optimal posting times):

| Time | Job |
|---|---|
| 01:30 | research collection (within research budget) |
| 02:30 | topic scoring → 15 candidates → select up to `daily_target` |
| 03:00 | fact-check, then scripts |
| 03:30+ | production + assembly + QC, one Reel at a time on the video queue |
| slots: 08:30, 12:30, 16:30, 19:30, 22:00 | publish (AUTONOMOUS only, gate re-evaluated) |
| +1h, +6h, +24h, +72h, +7d, +28d after publish | insights snapshots |
| Mon 04:00 | weekly analysis and report; weight update |
| 1st of month 05:00 | monthly report, cost review |

If a Reel is not `scheduled` by its slot, the slot is skipped and logged — the system never publishes a
lower-quality substitute to fill a slot.

---

## 8. Agents (LLM layer)

These "agents" are **code-orchestrated workflow steps** with typed inputs/outputs, not open-ended
autonomous loops: each step's output is validated and gated before the next runs. This keeps behaviour
auditable and costs bounded. Anthropic Managed Agents was considered and not chosen for the core pipeline,
because the pipeline needs deterministic gates, our own job records, and per-step cost reservation;
it can be revisited for the weekly analysis step later.

| Agent | Input | Output (Pydantic schema, via structured outputs) | Tools |
|---|---|---|---|
| Topic ideation & scoring | research observations, pillar config, history, current weights | 15 candidates with per-dimension scores and justification | none |
| Fact-checking | topic + draft claim list | claims with verdicts and citations (URL, publisher, date) | Anthropic web search server tool (`web_search_20260318`), web fetch |
| Scriptwriting | approved claims, pillar voice guide, hook performance notes | script, voiceover, storyboard scenes, on-screen text, visual prompts, sound notes, caption, hashtags, cover title | none |
| Caption/QC reviewer | script + caption | issues list (AI-sounding phrasing, repetition, policy) | none |
| Performance analyst | aggregated metrics tables | findings with sample sizes; explicitly associative language | none |

LLM conventions (`integrations/anthropic/`, Stage 4):

- Official `anthropic` Python SDK. Model is configurable **per agent** in settings; default `claude-opus-5-5`.
  Effort (`output_config.effort`) per agent; adaptive thinking.
- Structured outputs (`output_config.format`) validated by Pydantic; invalid output is a failed step, not
  silently repaired.
- Server-side refusal fallback enabled; refusals are recorded and surfaced.
- Prompt caching on the stable system prompt + pillar guide; usage (`input/output/cache` tokens) is written
  to `cost_ledger` for every call.
- Message Batches API (50% cost) for non-urgent weekly/monthly analysis.
- **Fact rule:** the script agent may only state claims that exist in `fact_claims` with verdict
  `supported`. A post-generation check extracts claims from the script and rejects any not traceable to an
  approved claim. Statistics need ≥2 independent sources or 1 primary source.

### Topic scoring model (transparent)

Eight dimensions, each scored 0–10 by the LLM with a one-line justification, then combined in code:

```
total = Σ w_d · score_d   (d ∈ curiosity, relevance, novelty, emotional_appeal, share_potential,
                                 visual_potential, factual_confidence, competition_inverse)
```

- `competition` is inverted (crowded topics score lower) and partly computed from research observations
  (count of similar recent high-performing Reels), not only judged by the LLM.
- Hard filters before ranking: factual_confidence < 6 → excluded; near-duplicate of anything published in
  the last 60 days (text similarity) → excluded.
- Diversity in selection: greedy selection with a penalty for same pillar / same sub-topic / high semantic
  overlap with already-selected topics; at most 2 per pillar per day by default.
- Weights are versioned in `scoring_weights`; every score row records the version used.

---

## 9. Research engine (HasData)

- `integrations/hasdata_mcp/`: MCP client (official `mcp` Python SDK, streamable HTTP) to HasData's hosted
  Instagram MCP server, authenticated with the HasData API key in the `x-api-key` header.
- **Confirmed 2026-12-08 by live `initialize` + `tools/list`:** endpoint
  `https://mcp.hasdata.com/mcp?apis=instagram` (server `hasdata-mcp-api-server` 1.0.0, protocol
  `2025-06-18`, responses as SSE). Listing tools needs no key; calling a tool needs `x-api-key`.
  Tools exposed (7):

  | Tool | Required args | Optional args | Use in research |
  |---|---|---|---|
  | `hasdata_instagram_reels_getInstagramReels` | `handle` | `limit` (≤12), `nextPageToken` | competitor Reels + metrics |
  | `hasdata_instagram_posts_getInstagramPosts` | `handle` | `limit` (≤12), `nextPageToken` | captions, hashtags |
  | `hasdata_instagram_profile_getInstagramProfile` | `handle` | — | follower counts, account context |
  | `hasdata_instagram_popular_getInstagramPopular` | `keyword` | `nextPageToken` | popular Reels per keyword/hashtag |
  | `hasdata_instagram_trending_getInstagramTrending` | — | — | logged-out popular/explore sections |
  | `hasdata_instagram_comments_getInstagramComments` | `url` | `nextPageToken`, `includeMusic` | audience questions (aggregate only) |
  | `hasdata_instagram_location_getInstagramLocation` | `locationId` or `url` | — | not used initially |

  **Documented by the tool descriptions** (tools/list): account and popular Reels carry play, like and comment
  counts, caption, hashtags, owner, timestamp and shortcode; account *posts* carry no play counts; trending
  returns sections of keywords with position and link. Failed calls return an MCP tool error
  `HasData API error: <status> …` (401 seen live); unknown or private handles return an `error` field.
  **Still to VERIFY with a working key:** the exact JSON key of each metric and of the item list (the
  normaliser tries the camelCase names used in the descriptions and records which it found), and the credit
  cost per call (HasData pages say 5 or 10; the app reserves `HASDATA_CREDITS_PER_CALL`, default 10).
- Behind an interface `InstagramResearchSource` (`research_engine/source.py`) so a REST client or another
  provider can replace it. Implemented in Stage 3: `integrations/hasdata_mcp/client.py` (sync wrapper over
  the `mcp` SDK), `research_engine/{cache,credits,normalize,runner,jobs}.py`, job type `research.run`
  (daily at `RESEARCH_LOCAL_TIME` while automation runs, or manually from the dashboard). Sources used:
  trending keywords, account Reels (seed accounts) and popular Reels (seed keywords); posts, comments and
  locations are not used yet.
- **Budget**: `RESEARCH_MONTHLY_CREDIT_LIMIT` and per-run limit. Each call reserves estimated credits first.
- **Cache**: request fingerprint (tool + normalised args) → `research_sources` with TTL (profiles 24 h,
  posts 6 h, hashtags 12 h, configurable). Cached responses are reused before spending credits.
- **Prioritisation**: a seed list of public accounts and hashtags per pillar (owner-editable), refreshed in
  rotation; accounts whose content historically yields high-confidence observations are refreshed more often.
- **Normalisation**: raw results → `research_observations`. Metrics are copied only when present in the
  response; missing → NULL. `confidence` reflects data completeness and sample size, not guesswork.
- **Pattern extraction**: an LLM step summarises *observed* patterns (hook structure, length, format) and
  must cite the observation IDs it used; uncited patterns are discarded.
- Only public data; no personal data beyond what is needed (account handle, public post URL, public metrics).

---

## 10. Video engine

### Provider adapters (`video_engine/providers/`)

```python
class VideoGenProvider(Protocol):
    name: str
    async def estimate_cost(self, req: VideoGenRequest) -> Money: ...
    async def submit(self, req: VideoGenRequest) -> ProviderJob: ...
    async def poll(self, job: ProviderJob) -> ProviderJobStatus: ...
    async def fetch(self, job: ProviderJob) -> GeneratedAsset: ...   # includes LicenceRecord
```

Same shape for `ImageGenProvider`, `TTSProvider` (must return word timings or we align afterwards),
`StockFootageProvider`, `MusicProvider`, `SFXProvider`. A registry maps capability → ordered provider list
**configured explicitly by the owner**; there is no implicit fallback. On provider failure the error is
recorded on the asset and, only if an alternative is configured, the next provider is tried.

Built-in, zero-cost local providers:

- **Motion graphics / animated diagrams**: rendered locally from a small scene DSL (title cards, counters,
  bar/line reveals, maps of labelled points, timelines) using Pillow/skia frames → FFmpeg.
- **Text animation and subtitles**: ASS subtitles with word-level highlight, burned in by FFmpeg (libass).

Candidate external providers (decided with the owner in Stage 5; none is assumed): text-to-video and
image generation APIs, a TTS provider with word timestamps, a stock library with a clear commercial licence
(e.g. Pexels/Pixabay-type licences), and a music library whose licence covers Instagram use, or tracks
the owner uploads with licence proof.

### Assembly (`video_engine/assembly/`)

1. Storyboard → scene plan (each scene 1.5–6 s; strong opening visual in first 1 s).
2. Assets normalised to 1080×1920, 30 fps, SDR BT.709; crop/scale with safe-area awareness.
3. Colour grade via a configurable `.cube` LUT per pillar (consistent look).
4. Voiceover + music bed (side-chain ducking) + SFX; two-pass `loudnorm` to target integrated loudness
   (default −14 LUFS, true peak ≤ −1 dBTP; configurable).
5. Burned-in captions in the safe zone (avoid bottom ~20% and right edge UI overlays).
6. Output H.264 High, yuv420p, AAC 48 kHz, `+faststart`. Cover frame exported separately.
   **VERIFY (Stage 6):** current Reels container/codec/duration/size requirements in Meta docs; encoded into
   QC thresholds in `config/qc.yaml`.

---

## 11. Quality control (Stage 5/6, `video_engine/qc/`)

Every check produces `{name, passed, measured, threshold}` stored in `qc_reports`. Any failure ⇒ `qc_failed`.

| Check | Method |
|---|---|
| Duration, resolution, aspect, codec, fps | `ffprobe` vs `config/qc.yaml` |
| Audio quality | `ebur128` loudness, true peak, silence detection, clipping |
| Broken media | `blackdetect`, `freezedetect`, decode full file without errors, non-empty audio and video streams |
| Subtitle sync | re-transcribe rendered audio (local Whisper-class model) and compare word timings with subtitle events (max offset threshold) |
| Text readability | min font size, max chars/line, contrast ratio of text vs sampled background ≥ 4.5:1 |
| Scene continuity | ≥ N distinct scenes (perceptual-hash distance between scenes), no scene > max length |
| Factual accuracy | every claim in final voiceover/on-screen text maps to a `supported` `fact_claim` |
| Licensing | every asset has a licence with `commercial_use_ok`; attribution included where required |
| Duplicate content | script text similarity (MinHash) and frame perceptual hashes vs last N published |
| Caption | length/hashtag limits, banned-phrase list, no unverifiable claims |
| Watermarks | provider outputs checked against known provider watermark regions where configurable |

---

## 12. Publishing (Stage 6, `publishing/`)

- **Auth**: OAuth 2.0 authorization-code flow from the dashboard, with `state` (CSRF) and PKCE where
  supported. Short-lived token exchanged for long-lived token; scheduled refresh before expiry; token
  encrypted at rest (AES-GCM, key from env/secret manager).
- **VERIFY (Stage 6):** which login path is used. Preferred: *Instagram API with Instagram Login* (works for
  professional accounts without a Facebook Page). Alternative: *Instagram API with Facebook Login* (requires a
  linked Facebook Page). Exact scope names and Graph API version are pinned in Stage 6 from current docs.
- **Flow**: gate → create container (`media_type=REELS`, `video_url` = HTTPS R2 URL, `caption`,
  `share_to_feed`, optional `cover_url`) → poll `status_code` until `FINISHED`/`ERROR`/`EXPIRED`
  with backoff → gate again → `media_publish` → store `ig_media_id` + permalink.
- **Quota**: read `GET /<IG_ID>/content_publishing_limit` before publishing; never assume a number.
- **Idempotency**: `content_key` unique; `published_media.content_id` unique. If a `media_publish` call
  times out with unknown outcome, the worker does **not** blindly retry: it lists the account's recent media and
  matches by caption hash and timestamp; only if not found does it retry.
- **Media URLs**: R2 object behind a public custom domain or a presigned URL with expiry well beyond
  container processing time; deleted/rotated after publication confirmation if desired.
- **AI disclosure — VERIFY (Stage 6):** whether the API exposes an AI-content label. Policy until then:
  photorealistic AI-generated scenes are disclosed in the caption.

---

## 13. Analytics and learning (Stage 7)

- Insights snapshots at fixed ages. Metric list is configuration, not code, because Meta changes it (e.g.
  `plays`/`impressions` were deprecated in 2025 in favour of `views`). Requested metrics include `views`,
  `reach`, `likes`, `comments`, `shares`, `saved`, `total_interactions`, `ig_reels_avg_watch_time`,
  `ig_reels_video_view_total_time`, profile visits and follows where available. A metric the API rejects is
  recorded `available=false`; it is never back-filled.
- Derived indicators only when inputs exist (e.g. engagement rate = interactions / reach;
  shares per 1k views; avg watch time / duration as a retention proxy, labelled as a proxy).
- Comparisons across pillar, hook type, duration bucket, publish hour, visual style, topic type with sample
  sizes and bootstrap confidence intervals. Language is associative ("associated with"), never causal.
- **Weight updates** (weekly): empirical-Bayes shrinkage toward the prior; minimum sample size per group;
  maximum change per week (±15% relative); 20% of daily slots reserved for exploration so the system does
  not collapse onto one pillar. Every change creates a new `scoring_weights` version with its reasoning.

---

## 14. Cost control (Stage 8, guard implemented in Stage 1)

- Paid call protocol: **estimate → reserve (ledger row `reserved`) → call → commit actual / release**.
- `backend/domain/budget.py` (Stage 1) refuses spending when: no monthly limit configured, credentials
  missing, kill switch engaged, monthly committed + reserved + estimate > limit, or per-video total > limit.
- Tracked: cost per provider, per category, per Reel, per *published* Reel, cost per 1,000 views (only when
  views are available), HasData credits used vs limit, generation failure rate and wasted spend.
- Avoid repeat generation: content-addressed asset cache (prompt + params hash) and resumable pipeline
  steps (a failed assembly does not regenerate already-paid assets).

---

## 15. Dashboard (Stage 2 shell, filled in by later stages)

Next.js (App Router) + TypeScript, Tailwind + shadcn/ui, TanStack Query, Recharts. API types generated from
FastAPI's OpenAPI schema (`openapi-typescript`). Pages: Overview, Research intelligence, Trending topics,
Content calendar, Production studio, Publishing queue, Published Reels, Analytics, Cost tracking, Settings,
Integrations, Automation logs. Global header shows effective mode, kill switch, and pause state at all times.

Auth: single owner account (argon2id password hash, optional TOTP), session in an httpOnly, Secure,
SameSite=Strict cookie; CSRF token on mutating requests; rate-limited login.

---

## 16. Security

- Secrets only via environment/secret manager; `.env` never committed. OAuth tokens and provider keys
  stored in DB are AES-GCM encrypted with `TOKEN_ENCRYPTION_KEY`.
- Structured JSON logs with a redaction processor (keys matching token/secret/password/key/authorization).
- Least-privilege scopes; integration health page shows granted vs required scopes.
- Every control action audited. Dependency pinning + CI (ruff, mypy, pytest, `pip-audit`, `npm audit`).
- Postgres not exposed publicly; Redis password-protected and private network only.
- Details in `docs/SECURITY.md` (Stage 9).

---

## 17. Deployment

Single-VM Docker Compose is the baseline (4 vCPU / 8 GB RAM suggested for FFmpeg work), with Caddy for TLS,
R2 for media and daily `pg_dump` to R2. Managed Postgres/Redis are drop-in replacements via URLs.
Backup/restore and deployment guides are produced in Stage 9.

---

## 18. Key risks and open questions

| Risk / question | Mitigation / when resolved |
|---|---|
| HasData MCP tool names, coverage of Reel view counts, credit cost per call | Stage 3 live test; metrics nullable |
| Meta login path, app review / access level for the owner's own account, scope names | Stage 6; owner must create Meta app |
| AI video provider quality, cost, licence terms and watermark behaviour | Stage 5 provider bake-off with the owner's budget |
| Music licensing that covers Instagram use via API publishing | Owner-supplied licensed library; QC blocks unlicensed audio |
| Fact-checking quality limits of web search | Primary-source preference, ≥2 sources for stats, reject on doubt |
| Meta metric deprecations | Metric list in config; unavailable metrics recorded, never imputed |
| Cost of 5 AI-generated Reels/day | Per-video budget; mixes local motion graphics and stock with generated scenes |
