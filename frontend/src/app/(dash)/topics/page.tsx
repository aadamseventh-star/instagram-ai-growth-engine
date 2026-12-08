"use client";

import { Badge, Card, Empty, ErrorNote, Loading, PageHeader, Table, Td } from "@/components/ui";
import { useApi } from "@/lib/api";
import { pillarName } from "@/lib/format";

const DIMS = ["curiosity", "relevance", "novelty", "emotional_appeal", "share_potential", "visual_potential", "factual_confidence", "competition"] as const;

interface Candidate {
  id: string; title: string; pillar: string; sub_topic: string | null; rank: number | null; selected: boolean;
  exclusion_reason: string | null; rationale: string | null;
  score: null | ({ total: number; weights_version: number; explanation: Record<string, string> } & Record<(typeof DIMS)[number], number>);
}

export default function TopicsPage() {
  const { data, error } = useApi<{ plan: { plan_date: string; target_count: number; timezone: string } | null; candidates: Candidate[] }>("/api/topics");
  if (error) return <ErrorNote message={error} />;
  if (!data) return <Loading />;
  return (
    <>
      <PageHeader title="Trending topics"
        description="Daily candidate topics ranked by a transparent eight-dimension score. Selected topics go to production." />
      <Card title={data.plan ? `Plan for ${data.plan.plan_date} · target ${data.plan.target_count}` : undefined}>
        {!data.plan ? (
          <Empty title="No topic plan yet">Topic scoring and selection are implemented in Stage 4.</Empty>
        ) : (
          <Table head={["Rank", "Topic", "Pillar", "Score", ...DIMS.map((d) => d.replace("_", " ")), "Status"]}>
            {data.candidates.map((c) => (
              <tr key={c.id}>
                <Td className="tabular">{c.rank ?? "—"}</Td>
                <Td><div className="font-medium">{c.title}</div>{c.rationale && <div className="text-xs text-slate-500">{c.rationale}</div>}</Td>
                <Td>{pillarName(c.pillar)}</Td>
                <Td className="tabular font-semibold">{c.score ? c.score.total.toFixed(1) : "—"}</Td>
                {DIMS.map((d) => <Td key={d} className="tabular text-slate-600">{c.score ? c.score[d].toFixed(0) : "—"}</Td>)}
                <Td>{c.selected ? <Badge tone="green">selected</Badge> : c.exclusion_reason ? <Badge tone="red">{c.exclusion_reason}</Badge> : <Badge>candidate</Badge>}</Td>
              </tr>
            ))}
          </Table>
        )}
      </Card>
    </>
  );
}
