"use client";

import { Card, Empty, ErrorNote, Loading, PageHeader, Stat, Table, Td } from "@/components/ui";
import { useApi } from "@/lib/api";
import { fmtNumber, fmtUsd } from "@/lib/format";

interface Costs {
  month: string;
  budget: { monthly_limit_usd: number | null; per_video_limit_usd: number | null; research_credit_limit: number | null };
  committed_usd: number;
  by_provider: { provider: string; category: string; status: string; amount_usd: number | null; units: number | null }[];
  generation_failures: number;
  cost_per_published_reel_usd: number | null;
  cost_per_1000_views_usd: number | null;
}

export default function CostsPage() {
  const { data, error } = useApi<Costs>("/api/costs");
  if (error) return <ErrorNote message={error} />;
  if (!data) return <Loading />;
  const b = data.budget;
  const pct = b.monthly_limit_usd ? Math.min(100, (data.committed_usd / b.monthly_limit_usd) * 100) : null;
  return (
    <>
      <PageHeader title="Cost tracking" description={`Month starting ${data.month}. Paid generation is refused until monthly and per-video limits are set (Settings).`} />
      {b.monthly_limit_usd === null && (
        <div className="mb-4 rounded-lg border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-800">
          No monthly budget is set, so all paid generation is currently blocked.
        </div>
      )}
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <Stat label="Spent this month" value={fmtUsd(data.committed_usd)} hint={b.monthly_limit_usd !== null ? `of ${fmtUsd(b.monthly_limit_usd)}` : "no limit set"} />
        <Stat label="Per-video limit" value={b.per_video_limit_usd === null ? "Not set" : fmtUsd(b.per_video_limit_usd)} />
        <Stat label="Cost per published Reel" value={data.cost_per_published_reel_usd === null ? null : fmtUsd(data.cost_per_published_reel_usd)} />
        <Stat label="Cost per 1,000 views" value={data.cost_per_1000_views_usd === null ? null : fmtUsd(data.cost_per_1000_views_usd)} />
      </div>
      {pct !== null && (
        <div className="mt-4 h-2 w-full rounded bg-slate-200">
          <div className={`h-2 rounded ${pct > 90 ? "bg-red-500" : pct > 70 ? "bg-amber-500" : "bg-emerald-500"}`} style={{ width: `${pct}%` }} />
        </div>
      )}
      <Card title="By provider" className="mt-6">
        {data.by_provider.length === 0 ? (
          <Empty title="No spending recorded this month" />
        ) : (
          <Table head={["Provider", "Category", "Status", "Amount", "Units"]}>
            {data.by_provider.map((r) => (
              <tr key={`${r.provider}-${r.category}-${r.status}`}>
                <Td>{r.provider}</Td><Td>{r.category}</Td><Td>{r.status}</Td>
                <Td className="tabular">{fmtUsd(r.amount_usd)}</Td><Td className="tabular">{fmtNumber(r.units)}</Td>
              </tr>
            ))}
          </Table>
        )}
        <p className="mt-3 text-xs text-slate-500">Failed generations this month: {data.generation_failures}</p>
      </Card>
    </>
  );
}
