# Autonomous Instagram Growth Engine

A self-hosted platform that researches, scripts, produces, quality-checks, publishes and analyses
original Instagram Reels across five content pillars, with a web dashboard, hard budget limits and an
emergency stop.

> **Status: Stages 1–2 of 10 are complete; Stage 3 (HasData research) is built but not yet verified with a
> working API key.** The database, API, owner controls, scheduler, research pipeline and the 12-page dashboard
> run with Docker Compose. Nothing connects to Instagram, Anthropic or any generation provider yet, and this
> is **not** production-ready. Progress is tracked in [docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md).

## Documents

| Document | Contents |
|---|---|
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | System design, data model, agents, video pipeline, publishing, analytics, security |
| [docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md) | Ten stages, deliverables and acceptance criteria |
| [docs/CREDENTIALS.md](docs/CREDENTIALS.md) | External accounts and keys needed, and when |
| [docs/CONTENT_POLICY.md](docs/CONTENT_POLICY.md) | Honesty, originality, licensing and platform-conduct rules |

## Safety model in one paragraph

Three modes: **development** (no publishing), **test** (everything except publishing; Reels are held for
review) and **autonomous**. The effective mode is the lower of the dashboard selection and the
`OPERATING_MODE_CEILING` deployment variable, and both default to development. Autonomous publishing also needs an
explicit owner activation. Before every Instagram write, `publishing/policy.py` re-checks the kill switch,
pause state, QC, fact-check, licences, duplicates, token, scopes and the account's real publishing quota.
Paid generation is refused until a monthly and a per-video budget are set.

## Run it with Docker

```bash
cp .env.example .env    # set POSTGRES_PASSWORD, REDIS_PASSWORD, SECRET_KEY, TOKEN_ENCRYPTION_KEY
docker compose up -d --build
docker compose exec api python -m backend.cli create-owner --email you@example.com
```

Open http://localhost (or `HTTP_PORT`) and sign in. `SITE_ADDRESS` set to a domain name makes Caddy obtain
HTTPS certificates automatically. In an emergency, without the dashboard:
`docker compose exec api python -m backend.cli kill-switch --engage`.

## Development

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -e '.[dev,api,db,worker]'
ruff check . && mypy && pytest     # integration tests also need TEST_DATABASE_URL (Postgres) and Redis
cd frontend && npm ci && npm run dev   # dashboard on :3000, proxies /api to :8000
```

Stack: Python 3.12+, FastAPI, SQLAlchemy, Pydantic, PostgreSQL, Redis + Celery, Next.js + TypeScript,
FFmpeg, Cloudflare R2, Docker, Anthropic API.
