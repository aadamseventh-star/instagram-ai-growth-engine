"use client";

import { useState } from "react";

import { Badge, Card, Empty, ErrorNote, Loading, PageHeader, Table, Td, statusTone } from "@/components/ui";
import { useApi } from "@/lib/api";
import { fmtDateTime } from "@/lib/format";

interface Job { id: string; job_type: string; idempotency_key: string; status: string; attempts: number; error: string | null; created_at: string; finished_at: string | null }
interface Audit { id: string; actor: string; action: string; created_at: string; ip: string | null; after: Record<string, unknown> | null }

export default function LogsPage() {
  const [tab, setTab] = useState<"jobs" | "audit">("jobs");
  const jobs = useApi<{ items: Job[] }>(tab === "jobs" ? "/api/logs/jobs" : null);
  const audit = useApi<{ items: Audit[] }>(tab === "audit" ? "/api/logs/audit" : null);
  const active = tab === "jobs" ? jobs : audit;
  return (
    <>
      <PageHeader title="Automation logs" description="Every scheduled job and every control change, newest first." />
      <div className="mb-4 flex gap-1 rounded-lg bg-slate-200/60 p-1 text-sm w-fit">
        {(["jobs", "audit"] as const).map((t) => (
          <button key={t} onClick={() => setTab(t)} className={`rounded-md px-3 py-1 ${tab === t ? "bg-white font-medium shadow-sm" : "text-slate-600"}`}>
            {t === "jobs" ? "Jobs" : "Audit log"}
          </button>
        ))}
      </div>
      <Card>
        {active.error ? <ErrorNote message={active.error} /> : !active.data ? <Loading /> : tab === "jobs" ? (
          jobs.data!.items.length === 0 ? <Empty title="No jobs have run yet" /> : (
            <Table head={["Created", "Type", "Key", "Status", "Attempts", "Finished", "Error"]}>
              {jobs.data!.items.map((j) => (
                <tr key={j.id}>
                  <Td className="whitespace-nowrap">{fmtDateTime(j.created_at)}</Td><Td>{j.job_type}</Td>
                  <Td className="font-mono text-xs">{j.idempotency_key}</Td>
                  <Td><Badge tone={statusTone(j.status)}>{j.status}</Badge></Td>
                  <Td className="tabular">{j.attempts}</Td><Td className="whitespace-nowrap">{fmtDateTime(j.finished_at)}</Td>
                  <Td className="max-w-md text-red-700">{j.error ?? ""}</Td>
                </tr>
              ))}
            </Table>
          )
        ) : audit.data!.items.length === 0 ? <Empty title="No control changes recorded" /> : (
          <Table head={["When", "Actor", "Action", "IP"]}>
            {audit.data!.items.map((a) => (
              <tr key={a.id}>
                <Td className="whitespace-nowrap">{fmtDateTime(a.created_at)}</Td><Td>{a.actor}</Td>
                <Td className="font-mono text-xs">{a.action}</Td><Td>{a.ip ?? "—"}</Td>
              </tr>
            ))}
          </Table>
        )}
      </Card>
    </>
  );
}
