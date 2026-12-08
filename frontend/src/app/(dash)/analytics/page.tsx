"use client";

import { Card, Empty, ErrorNote, Loading, PageHeader, Table, Td } from "@/components/ui";
import { useApi } from "@/lib/api";
import { fmtNumber, pillarName } from "@/lib/format";
import type { PillarPerformance } from "@/lib/types";

export default function AnalyticsPage() {
  const { data, error } = useApi<{ items: PillarPerformance[]; note: string }>("/api/analytics/pillars");
  if (error) return <ErrorNote message={error} />;
  if (!data) return <Loading />;
  const max = Math.max(1, ...data.items.map((i) => i.avg_views ?? 0));
  return (
    <>
      <PageHeader title="Analytics" description={data.note} />
      <Card title="Pillar comparison">
        {data.items.length === 0 ? (
          <Empty title="No analytics yet">Insights collection and hook, duration and posting-time comparisons arrive in Stage 7.</Empty>
        ) : (
          <Table head={["Pillar", "Published", "Avg views", "", "Sample"]}>
            {data.items.map((p) => (
              <tr key={p.pillar}>
                <Td>{pillarName(p.pillar)}</Td>
                <Td className="tabular">{p.published}</Td>
                <Td className="tabular">{p.views_available ? fmtNumber(p.avg_views) : "—"}</Td>
                <Td className="w-1/3">
                  {p.views_available && <div className="h-2 rounded bg-sky-500" style={{ width: `${((p.avg_views ?? 0) / max) * 100}%` }} />}
                </Td>
                <Td className="tabular text-slate-500">n={p.views_sample_size}</Td>
              </tr>
            ))}
          </Table>
        )}
      </Card>
    </>
  );
}
