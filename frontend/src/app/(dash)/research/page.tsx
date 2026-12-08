"use client";

import { Badge, Card, Empty, ErrorNote, Loading, PageHeader, Table, Td } from "@/components/ui";
import { useApi } from "@/lib/api";
import { fmtNumber, pillarName } from "@/lib/format";

interface Observation {
  id: string; source_url: string; research_date: string; topic: string; hook: string | null;
  views: number | null; likes: number | null; comments: number | null; category: string | null;
  pillar: string | null; observed_pattern: string | null; confidence: number;
}

export default function ResearchPage() {
  const { data, error } = useApi<{ items: Observation[] }>("/api/research/observations");
  if (error) return <ErrorNote message={error} />;
  if (!data) return <Loading />;
  return (
    <>
      <PageHeader title="Research intelligence"
        description="Observations from public Instagram data. Metrics are shown only when the source provided them; nothing is estimated." />
      <Card>
        {data.items.length === 0 ? (
          <Empty title="No research collected yet">Research collection through HasData is implemented in Stage 3.</Empty>
        ) : (
          <Table head={["Date", "Pillar", "Topic / hook", "Views", "Likes", "Comments", "Pattern", "Confidence", "Source"]}>
            {data.items.map((o) => (
              <tr key={o.id}>
                <Td className="whitespace-nowrap">{o.research_date}</Td>
                <Td>{o.pillar ? pillarName(o.pillar) : "—"}</Td>
                <Td><div className="font-medium">{o.topic}</div>{o.hook && <div className="text-slate-500">“{o.hook}”</div>}</Td>
                <Td className="tabular">{fmtNumber(o.views)}</Td>
                <Td className="tabular">{fmtNumber(o.likes)}</Td>
                <Td className="tabular">{fmtNumber(o.comments)}</Td>
                <Td className="max-w-xs text-slate-600">{o.observed_pattern ?? "—"}</Td>
                <Td><Badge tone={o.confidence >= 0.7 ? "green" : o.confidence >= 0.4 ? "amber" : "slate"}>{Math.round(o.confidence * 100)}%</Badge></Td>
                <Td><a className="text-sky-700 underline" href={o.source_url} target="_blank" rel="noreferrer noopener">link</a></Td>
              </tr>
            ))}
          </Table>
        )}
      </Card>
    </>
  );
}
