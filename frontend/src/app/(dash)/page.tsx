"use client";

import { Card, Empty, ErrorNote, Loading, PageHeader, Stat, Table, Td } from "@/components/ui";
import { useApi } from "@/lib/api";
import { fmtNumber, fmtUsd, pillarName } from "@/lib/format";
import type { Overview } from "@/lib/types";

export default function OverviewPage() {
  const { data, error } = useApi<Overview>("/api/overview");
  if (error) return <ErrorNote message={error} />;
  if (!data) return <Loading />;
  const metric = (m: { value: number | null; available: boolean }) => (m.available ? fmtNumber(m.value) : null);

  return (
    <>
      <PageHeader title="Overview"
        description={`Target ${data.daily_reel_target} Reels per day · schedule timezone ${data.timezone}. Figures appear only once real data exists.`} />
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <Stat label="Reels produced" value={fmtNumber(data.reels_produced)} hint="passed QC, all time" />
        <Stat label="Reels published" value={fmtNumber(data.reels_published)} />
        <Stat label="Failed jobs (7 days)" value={fmtNumber(data.failed_jobs_7d)} />
        <Stat label="Follower growth (30 days)" value={data.follower_growth_30d.available ? fmtNumber(data.follower_growth_30d.value) : null} />
        <Stat label="Total views" value={metric(data.total_views)} hint={data.total_views.available ? `${data.total_views.sample_size} Reels with data` : "from Instagram Insights"} />
        <Stat label="Total reach" value={metric(data.total_reach)} hint={data.total_reach.available ? `${data.total_reach.sample_size} Reels with data` : "from Instagram Insights"} />
        <Stat label="AI generation spend (month)" value={fmtUsd(data.ai_spend_month_usd)} hint="committed charges" />
        <Stat label="Research credits (month)" value={fmtNumber(data.research_credits_used_month)} hint="HasData" />
      </div>
      <Card title="Average performance by pillar" className="mt-6">
        {data.pillar_performance.length === 0 ? (
          <Empty title="No published Reels yet">Pillar comparisons appear after Reels are published and Insights are collected.</Empty>
        ) : (
          <Table head={["Pillar", "Published", "Avg views", "Reels with view data"]}>
            {data.pillar_performance.map((p) => (
              <tr key={p.pillar}>
                <Td>{pillarName(p.pillar)}</Td>
                <Td className="tabular">{p.published}</Td>
                <Td className="tabular">{p.views_available ? fmtNumber(p.avg_views) : "—"}</Td>
                <Td className="tabular">{p.views_sample_size}</Td>
              </tr>
            ))}
          </Table>
        )}
      </Card>
    </>
  );
}
