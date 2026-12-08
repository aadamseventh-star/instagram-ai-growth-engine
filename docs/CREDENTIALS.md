# Required external accounts and credentials

Nothing here is needed for Stages 1–2. Collect each item when its stage starts. **Never paste secrets into
chat, issues or commits** — they go into the server's `.env` file (or your host's secret manager) only.

| # | Service | Needed from | What you create | Env variables |
|---|---|---|---|---|
| 1 | Anthropic API | Stage 4 | Console account → API key; set a spend limit in the Console as well | `ANTHROPIC_API_KEY` |
| 2 | HasData | Stage 3 | Account + API key; note your monthly credit allowance | `HASDATA_API_KEY`, `RESEARCH_MONTHLY_CREDIT_LIMIT` |
| 3 | Cloudflare R2 (or S3-compatible) | Stage 5 | Bucket, API token (object read/write on that bucket), public custom domain or presigned URLs | `S3_ENDPOINT_URL`, `S3_BUCKET`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY`, `MEDIA_PUBLIC_BASE_URL` |
| 4 | Video / image / TTS / stock / music providers | Stage 5 | Chosen together after a costed comparison | provider-specific, e.g. `TTS_API_KEY` |
| 5 | Meta for Developers | Stage 6 | Developer account, a Meta app with the Instagram product, OAuth redirect URI | `META_APP_ID`, `META_APP_SECRET`, `META_REDIRECT_URI`, `META_GRAPH_API_VERSION` |
| 6 | Instagram | Stage 6 | The account switched to a **Professional (Creator or Business)** account | (connected via dashboard OAuth — no password is ever given to the app) |
| 7 | Hosting | Stage 9 | A VM or container host + a domain with DNS access | `PUBLIC_BASE_URL` |
| 8 | Alerts (optional) | Stage 8 | SMTP credentials or a webhook URL | `ALERT_WEBHOOK_URL` / `SMTP_*` |

## Budgets you must set (paid work is refused until you do)

- `MONTHLY_BUDGET_USD` — hard cap across all paid providers.
- `PER_VIDEO_BUDGET_USD` — hard cap per Reel.
- `RESEARCH_MONTHLY_CREDIT_LIMIT` — HasData credits.

These can later be edited in the dashboard; the environment values are the initial limits.

## HasData (Stage 3)

1. Create a HasData account and copy the API key from its dashboard. Check that the key works in HasData's
   own API playground before using it here.
2. Set `HASDATA_API_KEY` in `.env` on the server (never commit it). In a Claude Code cloud session the key is
   stored as an environment network secret for `mcp.hasdata.com` (header `x-api-key`) instead, and the app
   runs with `HASDATA_API_KEY=proxy-injected`.
3. In the dashboard: Settings → Budgets → "HasData credits / month". With no limit set, no call is made.
4. Optional: `HASDATA_CREDITS_PER_CALL` (default 10, reserved per call; HasData's public pages say 5 to 10
   for Instagram) and `HASDATA_USD_PER_CREDIT` (your plan price divided by its credits) for cost reporting.
5. Verify with one live call: `HASDATA_LIVE=1 HASDATA_API_KEY=... pytest tests/live -s`.

## Instagram connection (Stage 6, preview)

Detailed click-by-click steps will be written in Stage 6 against Meta's current UI. In outline: create a
Meta app, add the Instagram product, add your Instagram account as a tester/role on the app, set the
redirect URI to `https://<your-domain>/api/integrations/meta/callback`, then press **Connect Instagram** in
the dashboard's Integrations page and approve the requested permissions. Whether App Review is needed for
your own account depends on Meta's current access rules and will be confirmed then.
