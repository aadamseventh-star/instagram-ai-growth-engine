"use client";

import { Badge, Card, Empty, ErrorNote, Loading, PageHeader, Table, Td, statusTone } from "@/components/ui";
import { useApi } from "@/lib/api";
import { fmtDateTime, pillarName, statusLabel } from "@/lib/format";
import type { ContentRow } from "@/lib/types";

type QcCheck = { name: string; passed: boolean; measured: unknown; threshold: unknown };
type Row = ContentRow & { qc: null | { passed: boolean; checks: QcCheck[] } };

export default function StudioPage() {
  const { data, error } = useApi<{ items: Row[] }>("/api/production");
  const errors = useApi<{ content: ContentRow[]; jobs: { job_type: string; idempotency_key: string; error: string | null; created_at: string }[] }>("/api/production/errors");
  if (error) return <ErrorNote message={error} />;
  if (!data) return <Loading />;
  return (
    <>
      <PageHeader title="Video production studio" description="Reels moving through fact-checking, scripting, generation, assembly and quality control." />
      <Card title="In production">
        {data.items.length === 0 ? (
          <Empty title="Nothing in production">Script and video production are implemented in Stages 4–5.</Empty>
        ) : (
          <Table head={["Reel", "Pillar", "Status", "Quality checks", "Updated"]}>
            {data.items.map((r) => (
              <tr key={r.id}>
                <Td><div className="font-medium">{r.topic}</div><div className="text-xs text-slate-400">{r.content_key}</div></Td>
                <Td>{pillarName(r.pillar)}</Td>
                <Td><Badge tone={statusTone(r.status)}>{statusLabel(r.status)}</Badge></Td>
                <Td>{r.qc ? (
                  <ul className="space-y-0.5 text-xs">{r.qc.checks.map((c) => <li key={c.name} className={c.passed ? "text-emerald-700" : "text-red-700"}>{c.passed ? "✓" : "✗"} {c.name}</li>)}</ul>
                ) : "—"}</Td>
                <Td className="whitespace-nowrap">{fmtDateTime(r.updated_at)}</Td>
              </tr>
            ))}
          </Table>
        )}
      </Card>
      <Card title="Production errors" className="mt-6">
        {errors.data && errors.data.content.length + errors.data.jobs.length > 0 ? (
          <Table head={["When", "What", "Error"]}>
            {errors.data.content.map((c) => <tr key={c.id}><Td>{fmtDateTime(c.updated_at)}</Td><Td>{c.topic}</Td><Td className="text-red-700">{c.last_error}</Td></tr>)}
            {errors.data.jobs.map((j) => <tr key={j.idempotency_key}><Td>{fmtDateTime(j.created_at)}</Td><Td>{j.job_type}</Td><Td className="text-red-700">{j.error}</Td></tr>)}
          </Table>
        ) : <Empty title="No production errors" />}
      </Card>
    </>
  );
}
