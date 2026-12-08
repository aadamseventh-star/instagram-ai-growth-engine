"use client";

import { useState } from "react";

import { Badge, Button, Card, Empty, ErrorNote, Loading, PageHeader, Stat, statusTone, Table, Td } from "@/components/ui";
import { apiSend, useApi } from "@/lib/api";
import { fmtDateTime, fmtNumber, pillarName, statusLabel } from "@/lib/format";
import type { AppSettingsPayload } from "@/lib/types";

interface Observation {
  id: string; kind: "reel" | "trending_keyword"; source_url: string; research_date: string; topic: string;
  hook: string | null; owner_handle: string | null; posted_at: string | null; views: number | null;
  likes: number | null; comments: number | null; hashtags: string[] | null; position: number | null;
  category: string | null; pillar: string | null; observed_pattern: string | null; confidence: number;
}

interface Seed {
  id: string; pillar: string; kind: "account" | "keyword"; value: string; enabled: boolean; priority: number;
  last_collected_at: string | null; last_error: string | null;
}

interface RunResult {
  live_calls?: number; cache_hits?: number; credits_committed_estimate?: number; observations_created?: number;
  stopped_reason?: string | null; errors?: string[];
}

interface ResearchStatus {
  configured: boolean;
  integration: { status: string; last_checked_at: string | null; last_error: string | null };
  credits: { used_month: number; limit_month: number | null; per_call_estimate: number; note: string };
  schedule: { local_time: string; timezone: string; automation_running: boolean; max_calls_per_run: number };
  runs: { id: string; status: string; trigger: string | null; created_at: string; finished_at: string | null;
          error: string | null; result: RunResult | null }[];
}

const input = "rounded-lg border border-slate-300 px-3 py-1.5 text-sm";

function StatusPanel() {
  const { data, error, reload } = useApi<ResearchStatus>("/api/research/status");
  const [message, setMessage] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  if (error) return <ErrorNote message={error} />;
  if (!data) return <Loading />;

  async function runNow() {
    setBusy(true); setMessage(null);
    try {
      await apiSend("POST", "/api/research/run", { include_trending: true });
      setMessage({ ok: true, text: "Research run queued. It starts within a minute; refresh to see the result." });
      reload();
    } catch (e) {
      setMessage({ ok: false, text: e instanceof Error ? e.message : String(e) });
    } finally {
      setBusy(false);
    }
  }

  const c = data.credits;
  return (
    <Card title="Collection status" actions={<Button onClick={runNow} disabled={busy}>Run research now</Button>}>
      <div className="grid gap-3 md:grid-cols-4">
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="text-xs font-medium uppercase tracking-wide text-slate-500">HasData</div>
          <div className="mt-2"><Badge tone={statusTone(data.integration.status)}>{statusLabel(data.integration.status)}</Badge></div>
          <div className="mt-1 text-xs text-slate-400">
            {data.integration.last_checked_at ? `checked ${fmtDateTime(data.integration.last_checked_at)}` : "never checked by a live call"}
          </div>
        </div>
        <Stat label="Credits this month (est.)" value={`${fmtNumber(c.used_month)} / ${c.limit_month === null ? "no limit set" : fmtNumber(c.limit_month)}`}
          hint={`${c.per_call_estimate} credits reserved per call`} />
        <Stat label="Daily run" value={data.schedule.local_time}
          hint={`${data.schedule.timezone}; ${data.schedule.automation_running ? "automation on" : "automation off — manual runs only"}`} />
        <Stat label="Calls per run (max)" value={String(data.schedule.max_calls_per_run)} hint="cached responses do not count" />
      </div>
      {data.integration.last_error && <div className="mt-3"><ErrorNote message={`Last HasData error: ${data.integration.last_error}`} /></div>}
      {c.limit_month === null && (
        <p className="mt-3 text-sm text-amber-700">No research credit limit is set, so no HasData calls will be made. Set one in Settings → Budgets.</p>
      )}
      {message && <p className={`mt-3 text-sm ${message.ok ? "text-emerald-700" : "text-red-600"}`}>{message.text}</p>}
      <p className="mt-2 text-xs text-slate-400">{c.note}</p>

      <h3 className="mt-5 text-sm font-semibold text-slate-700">Recent runs</h3>
      {data.runs.length === 0 ? <p className="mt-1 text-sm text-slate-500">No research runs yet.</p> : (
        <ul className="mt-2 space-y-2 text-sm">
          {data.runs.map((r) => (
            <li key={r.id} className="rounded-lg border border-slate-200 p-2">
              <div className="flex flex-wrap items-center gap-2">
                <Badge tone={statusTone(r.status)}>{statusLabel(r.status)}</Badge>
                <span className="text-slate-500">{r.trigger ?? "—"} · {fmtDateTime(r.created_at)}</span>
              </div>
              {r.result && (
                <div className="mt-1 text-slate-600">
                  {r.result.live_calls ?? 0} live calls, {r.result.cache_hits ?? 0} cached, {r.result.observations_created ?? 0} new observations,
                  ~{r.result.credits_committed_estimate ?? 0} credits
                  {r.result.stopped_reason && <span className="text-amber-700"> — stopped: {r.result.stopped_reason}</span>}
                </div>
              )}
              {r.error && <div className="mt-1 text-red-600">{r.error}</div>}
              {r.result?.errors?.map((e) => <div key={e} className="mt-1 text-xs text-red-600">{e}</div>)}
            </li>
          ))}
        </ul>
      )}
    </Card>
  );
}

function SeedsPanel() {
  const seeds = useApi<{ items: Seed[] }>("/api/research/seeds");
  const settings = useApi<AppSettingsPayload>("/api/settings");
  const [pillar, setPillar] = useState("science");
  const [kind, setKind] = useState<"account" | "keyword">("keyword");
  const [value, setValue] = useState("");
  const [err, setErr] = useState<string | null>(null);

  if (seeds.error || settings.error) return <ErrorNote message={(seeds.error ?? settings.error)!} />;
  if (!seeds.data || !settings.data) return <Loading />;
  const existing = new Set(seeds.data.items.map((s) => `${s.kind}:${s.value}`));

  async function act(fn: () => Promise<unknown>) {
    setErr(null);
    try { await fn(); seeds.reload(); } catch (e) { setErr(e instanceof Error ? e.message : String(e)); }
  }
  const add = (p: string, k: string, v: string) => act(() => apiSend("POST", "/api/research/seeds", { pillar: p, kind: k, value: v }));

  return (
    <Card title="Sources to research" className="mt-6">
      <p className="mb-3 text-sm text-slate-500">
        Public Instagram accounts (their latest Reels) and keywords or hashtags (Instagram&apos;s popular Reels for that term).
        Each enabled source costs one HasData call per run unless a recent cached response exists.
      </p>
      <div className="flex flex-wrap items-end gap-2">
        <select className={input} value={pillar} onChange={(e) => setPillar(e.target.value)}>
          {settings.data.pillars.map((p) => <option key={p.key} value={p.key}>{p.name}</option>)}
        </select>
        <select className={input} value={kind} onChange={(e) => setKind(e.target.value as "account" | "keyword")}>
          <option value="keyword">Keyword / hashtag</option>
          <option value="account">Public account</option>
        </select>
        <input className={`${input} w-56`} placeholder={kind === "account" ? "username" : "e.g. black holes"} value={value}
          onChange={(e) => setValue(e.target.value)} />
        <Button disabled={!value.trim()} onClick={() => add(pillar, kind, value).then(() => setValue(""))}>Add</Button>
      </div>
      {err && <p className="mt-2 text-sm text-red-600">{err}</p>}

      <div className="mt-5 space-y-5">
        {settings.data.pillars.map((p) => {
          const list = seeds.data!.items.filter((s) => s.pillar === p.key);
          const suggestions = p.sub_topics.filter((t) => !existing.has(`keyword:${t.toLowerCase()}`));
          return (
            <div key={p.key}>
              <h3 className="text-sm font-semibold text-slate-700">{p.name}</h3>
              {list.length === 0 && <p className="text-sm text-slate-500">No sources yet.</p>}
              <ul className="mt-1 divide-y divide-slate-100">
                {list.map((s) => (
                  <li key={s.id} className="flex flex-wrap items-center gap-3 py-1.5 text-sm">
                    <label className="flex items-center gap-1">
                      <input type="checkbox" checked={s.enabled}
                        onChange={(e) => act(() => apiSend("PATCH", `/api/research/seeds/${s.id}`, { enabled: e.target.checked }))} />
                      <span className={s.enabled ? "" : "text-slate-400 line-through"}>{s.kind === "account" ? `@${s.value}` : s.value}</span>
                    </label>
                    <Badge>{s.kind}</Badge>
                    <span className="text-xs text-slate-400">
                      {s.last_collected_at ? `collected ${fmtDateTime(s.last_collected_at)}` : "not collected yet"}
                    </span>
                    {s.last_error && <span className="text-xs text-red-600">{s.last_error}</span>}
                    <button className="ml-auto text-xs text-red-600 hover:underline"
                      onClick={() => act(() => apiSend("DELETE", `/api/research/seeds/${s.id}`))}>Remove</button>
                  </li>
                ))}
              </ul>
              {suggestions.length > 0 && (
                <div className="mt-1 flex flex-wrap gap-1">
                  {suggestions.map((t) => (
                    <button key={t} onClick={() => add(p.key, "keyword", t)}
                      className="rounded-full border border-dashed border-slate-300 px-2 py-0.5 text-xs text-slate-600 hover:bg-slate-50">
                      + {t}
                    </button>
                  ))}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </Card>
  );
}

function Observations() {
  const [kind, setKind] = useState<"reel" | "trending_keyword">("reel");
  const { data, error } = useApi<{ items: Observation[] }>(`/api/research/observations?kind=${kind}&limit=200`);
  const tab = (k: typeof kind, label: string) => (
    <button onClick={() => setKind(k)}
      className={`rounded-lg px-3 py-1 text-sm ${kind === k ? "bg-slate-900 text-white" : "text-slate-600 hover:bg-slate-100"}`}>{label}</button>
  );
  return (
    <Card title="Observations" className="mt-6" actions={<div className="flex gap-1">{tab("reel", "Reels")}{tab("trending_keyword", "Trending keywords")}</div>}>
      {error ? <ErrorNote message={error} /> : !data ? <Loading /> : data.items.length === 0 ? (
        <Empty title="No research collected yet">
          Add sources above, set a research credit limit, then run research. Observations appear here with the metrics HasData returned.
        </Empty>
      ) : kind === "reel" ? (
        <Table head={["Date", "Pillar", "Account", "Caption / hook", "Plays", "Likes", "Comments", "Posted", "Data completeness", "Source"]}>
          {data.items.map((o) => (
            <tr key={o.id}>
              <Td className="whitespace-nowrap">{o.research_date}</Td>
              <Td>{o.pillar ? pillarName(o.pillar) : "—"}{o.category && <div className="text-xs text-slate-400">{o.category}</div>}</Td>
              <Td>{o.owner_handle ? `@${o.owner_handle}` : "—"}</Td>
              <Td className="max-w-md"><div className="line-clamp-2 font-medium">{o.hook ?? o.topic}</div>
                {o.hashtags && o.hashtags.length > 0 && <div className="text-xs text-slate-400">#{o.hashtags.slice(0, 5).join(" #")}</div>}</Td>
              <Td className="tabular">{fmtNumber(o.views)}</Td>
              <Td className="tabular">{fmtNumber(o.likes)}</Td>
              <Td className="tabular">{fmtNumber(o.comments)}</Td>
              <Td className="whitespace-nowrap">{o.posted_at ? fmtDateTime(o.posted_at) : "—"}</Td>
              <Td><Badge tone={o.confidence >= 0.8 ? "green" : o.confidence >= 0.4 ? "amber" : "slate"}>{Math.round(o.confidence * 100)}%</Badge></Td>
              <Td><a className="text-sky-700 underline" href={o.source_url} target="_blank" rel="noreferrer noopener">open</a></Td>
            </tr>
          ))}
        </Table>
      ) : (
        <Table head={["Date", "Keyword", "Instagram section", "Position", "Source"]}>
          {data.items.map((o) => (
            <tr key={o.id}>
              <Td className="whitespace-nowrap">{o.research_date}</Td>
              <Td className="font-medium">{o.topic}</Td>
              <Td>{o.category ?? "—"}</Td>
              <Td className="tabular">{o.position ?? "—"}</Td>
              <Td><a className="text-sky-700 underline" href={o.source_url} target="_blank" rel="noreferrer noopener">open</a></Td>
            </tr>
          ))}
        </Table>
      )}
      <p className="mt-3 text-xs text-slate-400">
        “—” means the source did not provide the value; nothing is estimated. Data completeness is the share of plays, likes,
        comments, caption and posting time that were present.
      </p>
    </Card>
  );
}

export default function ResearchPage() {
  return (
    <>
      <PageHeader title="Research intelligence"
        description="Public Instagram data collected through HasData. Metrics are shown only when the source provided them." />
      <StatusPanel />
      <SeedsPanel />
      <Observations />
    </>
  );
}
