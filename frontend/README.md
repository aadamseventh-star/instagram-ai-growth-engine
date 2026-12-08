# frontend

Next.js 16 (App Router) + TypeScript + Tailwind dashboard for the Growth Engine.

```bash
npm install
API_URL=http://localhost:8000 npm run dev   # proxies /api/* to the FastAPI backend
npm run lint && npx tsc --noEmit && npm run build
```

Pages: Overview, Research intelligence, Trending topics, Content calendar, Production studio,
Publishing queue, Published Reels, Analytics, Cost tracking, Settings, Integrations, Automation logs.

Every figure comes from the API; pages show explicit empty states instead of placeholder numbers.
Note `AGENTS.md`: this Next.js version differs from older releases — read `node_modules/next/dist/docs/`.
