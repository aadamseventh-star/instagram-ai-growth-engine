"use client";

import { useState } from "react";

import { Button, Card, ErrorNote, Loading, PageHeader } from "@/components/ui";
import { apiSend, useApi } from "@/lib/api";
import type { AppSettingsPayload, Budget, Slot } from "@/lib/types";

const WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
const input = "rounded-lg border border-slate-300 px-3 py-1.5 text-sm";

function useSaver() {
  const [message, setMessage] = useState<{ ok: boolean; text: string } | null>(null);
  async function save(fn: () => Promise<unknown>, okText = "Saved") {
    setMessage(null);
    try {
      await fn();
      setMessage({ ok: true, text: okText });
    } catch (e) {
      setMessage({ ok: false, text: e instanceof Error ? e.message : String(e) });
    }
  }
  const note = message && <span className={`text-sm ${message.ok ? "text-emerald-700" : "text-red-600"}`}>{message.text}</span>;
  return { save, note };
}

// The forms below are re-keyed on fresh server data so they reset to what was saved; their "Saved" notes
// therefore live in the parent (useSaver there), or a successful save would remount the form and hide it.
type Saver = ReturnType<typeof useSaver>;

function GeneralSettings({ s, reload, saver }: { s: AppSettingsPayload; reload: () => void; saver: Saver }) {
  const [timezone, setTimezone] = useState(s.timezone);
  const [target, setTarget] = useState(s.daily_reel_target);
  const [enabled, setEnabled] = useState(() => new Set(s.pillars.filter((p) => p.enabled).map((p) => p.key)));
  const { save, note } = saver;
  const zones = Intl.supportedValuesOf("timeZone");

  return (
    <Card title="Schedule and content">
      <div className="grid gap-4 md:grid-cols-2">
        <label className="text-sm font-medium text-slate-700">
          Scheduling timezone
          <select className={`mt-1 block w-full ${input}`} value={timezone} onChange={(e) => setTimezone(e.target.value)}>
            {!zones.includes(timezone) && <option value={timezone}>{timezone}</option>}
            {zones.map((z) => <option key={z} value={z}>{z}</option>)}
          </select>
        </label>
        <label className="text-sm font-medium text-slate-700">
          Daily Reel target (max {s.max_daily_reel_target})
          <input type="number" min={0} max={s.max_daily_reel_target} className={`mt-1 block w-full ${input}`}
            value={target} onChange={(e) => setTarget(Number(e.target.value))} />
        </label>
      </div>
      <fieldset className="mt-5">
        <legend className="text-sm font-medium text-slate-700">Content pillars</legend>
        <div className="mt-2 grid gap-2 md:grid-cols-2">
          {s.pillars.map((p) => (
            <label key={p.key} className="flex items-start gap-2 rounded-lg border border-slate-200 p-3 text-sm">
              <input type="checkbox" className="mt-0.5" checked={enabled.has(p.key)}
                onChange={(e) => {
                  const next = new Set(enabled);
                  if (e.target.checked) next.add(p.key); else next.delete(p.key);
                  setEnabled(next);
                }} />
              <span>
                <span className="font-medium">{p.name}</span>
                <span className="block text-xs text-slate-500">{p.sub_topics.join(" · ")}</span>
              </span>
            </label>
          ))}
        </div>
      </fieldset>
      <div className="mt-5 flex items-center gap-3">
        <Button onClick={() => save(async () => {
          await apiSend("PUT", "/api/settings", { timezone, daily_reel_target: target, enabled_pillars: [...enabled] });
          reload();
        })}>Save</Button>
        {note}
      </div>
    </Card>
  );
}

function SlotsEditor({ initial, reload, saver }: { initial: Slot[]; reload: () => void; saver: Saver }) {
  const [slots, setSlots] = useState<Slot[]>(initial.map((s) => ({ ...s, local_time: s.local_time.slice(0, 5) })));
  const { save, note } = saver;
  const update = (i: number, patch: Partial<Slot>) => setSlots(slots.map((s, j) => (j === i ? { ...s, ...patch } : s)));

  return (
    <Card title="Publishing slots" className="mt-6">
      <p className="mb-3 text-sm text-slate-500">Local times in the scheduling timezone. The first N enabled slots of a day are used, where N is the daily target.</p>
      <div className="space-y-2">
        {slots.map((s, i) => (
          <div key={i} className="flex flex-wrap items-center gap-3 rounded-lg border border-slate-200 p-2 text-sm">
            <input type="time" className={input} value={s.local_time} onChange={(e) => update(i, { local_time: e.target.value })} />
            <div className="flex gap-1">
              {WEEKDAYS.map((d, bit) => (
                <label key={d} className="flex items-center gap-0.5 text-xs">
                  <input type="checkbox" checked={Boolean(s.weekday_mask & (1 << bit))}
                    onChange={(e) => update(i, { weekday_mask: e.target.checked ? s.weekday_mask | (1 << bit) : s.weekday_mask & ~(1 << bit) })} />
                  {d}
                </label>
              ))}
            </div>
            <label className="flex items-center gap-1 text-xs">
              <input type="checkbox" checked={s.enabled} onChange={(e) => update(i, { enabled: e.target.checked })} /> enabled
            </label>
            <button className="ml-auto text-xs text-red-600 hover:underline" onClick={() => setSlots(slots.filter((_, j) => j !== i))}>Remove</button>
          </div>
        ))}
      </div>
      <div className="mt-4 flex items-center gap-3">
        <Button variant="secondary" onClick={() => setSlots([...slots, { position: slots.length + 1, local_time: "12:00", weekday_mask: 127, enabled: true }])}>Add slot</Button>
        <Button onClick={() => save(async () => {
          const body = [...slots].sort((a, b) => a.local_time.localeCompare(b.local_time)).map((s, i) => ({ ...s, position: i + 1 }));
          await apiSend("PUT", "/api/settings/slots", body);
          reload();
        })}>Save slots</Button>
        {note}
      </div>
    </Card>
  );
}

function BudgetEditor() {
  const { data, error, reload } = useApi<Budget>("/api/budgets/current");
  const saver = useSaver();
  if (error) return <ErrorNote message={error} />;
  if (!data) return <Loading />;
  return <BudgetForm key={JSON.stringify(data)} b={data} reload={reload} saver={saver} />;
}

function BudgetForm({ b, reload, saver }: { b: Budget; reload: () => void; saver: Saver }) {
  const [monthly, setMonthly] = useState(b.monthly_limit_usd ?? "");
  const [perVideo, setPerVideo] = useState(b.per_video_limit_usd ?? "");
  const [credits, setCredits] = useState(b.research_credit_limit?.toString() ?? "");
  const { save, note } = saver;
  const orNull = (v: string) => (v.trim() === "" ? null : v.trim());
  return (
    <Card title="Budgets (current month)" className="mt-6">
      <p className="mb-3 text-sm text-slate-500">Leave a field empty to block that kind of spending entirely.</p>
      <div className="grid gap-4 md:grid-cols-3">
        <label className="text-sm font-medium text-slate-700">Monthly limit (USD)
          <input inputMode="decimal" className={`mt-1 block w-full ${input}`} value={monthly} onChange={(e) => setMonthly(e.target.value)} /></label>
        <label className="text-sm font-medium text-slate-700">Per-video limit (USD)
          <input inputMode="decimal" className={`mt-1 block w-full ${input}`} value={perVideo} onChange={(e) => setPerVideo(e.target.value)} /></label>
        <label className="text-sm font-medium text-slate-700">HasData credits / month
          <input inputMode="numeric" className={`mt-1 block w-full ${input}`} value={credits} onChange={(e) => setCredits(e.target.value)} /></label>
      </div>
      <div className="mt-4 flex items-center gap-3">
        <Button onClick={() => save(async () => {
          await apiSend("PUT", "/api/budgets/current", {
            monthly_limit_usd: orNull(monthly), per_video_limit_usd: orNull(perVideo),
            research_credit_limit: orNull(credits) === null ? null : Number(credits),
          });
          reload();
        })}>Save budgets</Button>
        {note}
      </div>
    </Card>
  );
}

export default function SettingsPage() {
  const { data, error, reload } = useApi<AppSettingsPayload>("/api/settings");
  const generalSaver = useSaver();
  const slotsSaver = useSaver();
  if (error) return <ErrorNote message={error} />;
  if (!data) return <Loading />;
  return (
    <>
      <PageHeader title="Settings" description="Changes take effect within a minute and are recorded in the audit log." />
      <GeneralSettings key={`g-${JSON.stringify(data)}`} s={data} reload={reload} saver={generalSaver} />
      <SlotsEditor key={`s-${JSON.stringify(data.slots)}`} initial={data.slots} reload={reload} saver={slotsSaver} />
      <BudgetEditor />
    </>
  );
}
