// Dashboard smoke test: log in, visit all 12 pages, exercise the emergency stop, check for console errors.
// Usage: BASE_URL=http://localhost:3000 OWNER_EMAIL=... OWNER_PASSWORD=... SHOTS_DIR=/tmp/shots node tests/e2e/dashboard.smoke.mjs
import { createRequire } from "node:module";

// Resolved via require() so a globally installed Playwright (NODE_PATH) works too.
const { chromium } = createRequire(import.meta.url)("playwright");

const BASE = process.env.BASE_URL ?? "http://localhost:3000";
const EMAIL = process.env.OWNER_EMAIL;
const PASSWORD = process.env.OWNER_PASSWORD;
const SHOTS = process.env.SHOTS_DIR;
const PAGES = [
  ["/", "Overview"], ["/research", "Research intelligence"], ["/topics", "Trending topics"],
  ["/calendar", "Content calendar"], ["/studio", "Video production studio"], ["/queue", "Publishing queue"],
  ["/published", "Published Reels"], ["/analytics", "Analytics"], ["/costs", "Cost tracking"],
  ["/settings", "Settings"], ["/integrations", "Integrations"], ["/logs", "Automation logs"],
];

const failures = [];
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
let recording = false; // the unauthenticated visit below produces expected 401s
page.on("console", (m) => { if (recording && m.type() === "error") failures.push(`console error on ${page.url()}: ${m.text()}`); });
page.on("pageerror", (e) => failures.push(`page error on ${page.url()}: ${e.message}`));
// A page "fails to load" when one of its API reads fails. (Red badges and error notes can be correct data,
// e.g. a provider's recorded error, so the rendered colour is not a signal.)
page.on("response", (r) => {
  const url = new URL(r.url());
  if (recording && url.pathname.startsWith("/api/") && r.request().method() === "GET" && r.status() >= 400)
    failures.push(`GET ${url.pathname} returned ${r.status()} on ${page.url()}`);
});

// Unauthenticated visit is sent to the login page.
await page.goto(`${BASE}/`);
await page.waitForURL("**/login");

await page.fill('input[type="email"]', EMAIL);
await page.fill('input[type="password"]', PASSWORD);
await page.click('button[type="submit"]');
await page.waitForURL(`${BASE}/`);
recording = true;

for (const [path, heading] of PAGES) {
  await page.goto(`${BASE}${path}`);
  await page.getByRole("heading", { level: 1, name: heading }).waitFor({ timeout: 10000 });
  await page.waitForLoadState("networkidle");
  if (SHOTS) await page.screenshot({ path: `${SHOTS}/${path === "/" ? "overview" : path.slice(1)}.png`, fullPage: true });
}

// Emergency stop round trip.
await page.goto(`${BASE}/`);
await page.getByRole("button", { name: "Emergency stop" }).click();
await page.getByText("Emergency stop engaged").waitFor();
if (SHOTS) await page.screenshot({ path: `${SHOTS}/kill-switch.png` });
await page.getByRole("button", { name: "Release emergency stop" }).click();
await page.fill('div[role="dialog"] input[type="password"]', PASSWORD);
await page.getByRole("button", { name: "Release", exact: true }).click();
await page.getByRole("button", { name: "Emergency stop" }).waitFor();

await browser.close();
if (failures.length) {
  console.error("FAILED:\n" + failures.join("\n"));
  process.exit(1);
}
console.log(`OK: login, ${PAGES.length} pages, emergency stop round trip, no console errors`);
