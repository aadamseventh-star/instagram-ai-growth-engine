"use client";

import { useState } from "react";

import { apiSend, useApi } from "@/lib/api";
import { fmtDateTime } from "@/lib/format";
import type { Controls, Mode } from "@/lib/types";

import { Badge, Button } from "./ui";

const MODE_TONE = { development: "slate", test: "amber", autonomous: "green" } as const;

function PasswordPrompt({ title, body, confirmLabel, danger, onSubmit, onCancel }: {
  title: string; body: string; confirmLabel: string; danger?: boolean;
  onSubmit: (password: string) => Promise<void>; onCancel: () => void;
}) {
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/40 p-4" role="dialog" aria-modal>
      <form className="w-full max-w-md rounded-xl bg-white p-6 shadow-xl"
        onSubmit={async (e) => {
          e.preventDefault();
          setBusy(true);
          setError(null);
          try { await onSubmit(password); } catch (err) { setError(err instanceof Error ? err.message : String(err)); } finally { setBusy(false); }
        }}>
        <h2 className="text-lg font-semibold">{title}</h2>
        <p className="mt-2 text-sm text-slate-600">{body}</p>
        <label className="mt-4 block text-sm font-medium text-slate-700">
          Your password
          <input type="password" autoFocus required value={password} onChange={(e) => setPassword(e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
        </label>
        {error && <p className="mt-3 text-sm text-red-600">{error}</p>}
        <div className="mt-5 flex justify-end gap-2">
          <Button variant="secondary" onClick={onCancel}>Cancel</Button>
          <Button type="submit" variant={danger ? "danger" : "primary"} disabled={busy || !password}>{confirmLabel}</Button>
        </div>
      </form>
    </div>
  );
}

export default function ControlsBar() {
  const { data: c, error, reload } = useApi<Controls>("/api/controls");
  const [prompt, setPrompt] = useState<null | "autonomous" | "release">(null);
  const [actionError, setActionError] = useState<string | null>(null);

  async function act(path: string, body: unknown) {
    setActionError(null);
    try {
      await apiSend("POST", path, body);
      reload();
    } catch (e) {
      setActionError(e instanceof Error ? e.message : String(e));
    }
  }

  if (error) return <div className="border-b border-red-200 bg-red-50 px-6 py-2 text-sm text-red-700">Controls unavailable: {error}</div>;
  if (!c) return <div className="h-14 border-b border-slate-200 bg-white" />;

  const modes: Mode[] = ["development", "test", "autonomous"];
  return (
    <>
      {c.kill_switch_engaged && (
        <div className="bg-red-600 px-6 py-2 text-sm font-medium text-white">
          Emergency stop engaged — automation, publishing and paid generation are halted.
        </div>
      )}
      <div className="flex flex-wrap items-center gap-x-6 gap-y-2 border-b border-slate-200 bg-white px-6 py-3 text-sm">
        <div className="flex items-center gap-2">
          <span className="text-slate-500">Mode</span>
          <Badge tone={MODE_TONE[c.effective_mode]}>{c.effective_mode}</Badge>
          <select aria-label="Select operating mode" value={c.selected_mode}
            onChange={(e) => {
              const mode = e.target.value as Mode;
              if (mode === "autonomous") setPrompt("autonomous");
              else void act("/api/controls/mode", { mode });
            }}
            className="w-44 rounded-md border border-slate-300 bg-white px-2 py-1 text-sm">
            {modes.map((m) => (
              <option key={m} value={m} disabled={m === "autonomous" && c.mode_ceiling !== "autonomous"}>
                {m}{m === "autonomous" && c.mode_ceiling !== "autonomous" ? " (locked)" : ""}
              </option>
            ))}
          </select>
          {c.selected_mode !== c.effective_mode && (
            <span className="text-xs text-slate-400">capped by ceiling “{c.mode_ceiling}”</span>
          )}
        </div>
        <label className="flex items-center gap-2">
          <input type="checkbox" checked={c.automation_running} disabled={c.kill_switch_engaged}
            onChange={(e) => void act("/api/controls/automation-running", { value: e.target.checked })} />
          Automation running
        </label>
        <label className="flex items-center gap-2">
          <input type="checkbox" checked={c.publishing_paused}
            disabled={c.kill_switch_engaged && c.publishing_paused}
            onChange={(e) => void act("/api/controls/publishing-paused", { value: e.target.checked })} />
          Publishing paused
        </label>
        <span className="text-xs text-slate-400">Scheduler heartbeat: {fmtDateTime(c.scheduler_heartbeat_at)}</span>
        <div className="ml-auto">
          {c.kill_switch_engaged ? (
            <Button variant="secondary" onClick={() => setPrompt("release")}>Release emergency stop</Button>
          ) : (
            <Button variant="danger" onClick={() => void act("/api/controls/kill-switch", { engaged: true })}>
              Emergency stop
            </Button>
          )}
        </div>
        {actionError && <div className="w-full text-sm text-red-600">{actionError}</div>}
      </div>
      {prompt === "autonomous" && (
        <PasswordPrompt title="Activate autonomous publishing"
          body="Reels that pass every quality, fact-check, licensing and quota gate will be published to Instagram without further review. You can stop this at any time with the emergency stop."
          confirmLabel="Activate" onCancel={() => setPrompt(null)}
          onSubmit={async (password) => { await apiSend("POST", "/api/controls/mode", { mode: "autonomous", password }); setPrompt(null); reload(); }} />
      )}
      {prompt === "release" && (
        <PasswordPrompt title="Release the emergency stop"
          body="This only lifts the stop. Automation and publishing stay off until you turn them back on, and autonomous mode must be re-activated."
          confirmLabel="Release" danger onCancel={() => setPrompt(null)}
          onSubmit={async (password) => { await apiSend("POST", "/api/controls/kill-switch", { engaged: false, password }); setPrompt(null); reload(); }} />
      )}
    </>
  );
}
