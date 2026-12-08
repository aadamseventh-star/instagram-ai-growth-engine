"use client";

import { Card, Empty, ErrorNote, Loading, PageHeader, Table, Td } from "@/components/ui";
import { useApi } from "@/lib/api";
import { fmtDateTime, fmtNumber, pillarName } from "@/lib/format";
import type { ContentRow } from "@/lib/types";

interface Item { content: ContentRow; ig_media_id: string; permalink: string | null; published_at: string; metrics: Record<string, number | null> }
const COLS = ["views", "reach", "likes", "comments", "shares", "saved"];

export default function PublishedPage() {
  const { data, error } = useApi<{ items: Item[] }>("/api/published");
  if (error) return <ErrorNote message={error} />;
  if (!data) return <Loading />;
  return (
    <>
      <PageHeader title="Published Reels" description="Latest available Insights per Reel. A dash means Instagram has not provided that metric." />
      <Card>
        {data.items.length === 0 ? (
          <Empty title="Nothing published yet" />
        ) : (
          <Table head={["Published", "Reel", "Pillar", ...COLS, "Link"]}>
            {data.items.map((p) => (
              <tr key={p.ig_media_id}>
                <Td className="whitespace-nowrap">{fmtDateTime(p.published_at)}</Td>
                <Td className="font-medium">{p.content.topic}</Td>
                <Td>{pillarName(p.content.pillar)}</Td>
                {COLS.map((c) => <Td key={c} className="tabular">{fmtNumber(p.metrics[c])}</Td>)}
                <Td>{p.permalink ? <a className="text-sky-700 underline" href={p.permalink} target="_blank" rel="noreferrer noopener">open</a> : "—"}</Td>
              </tr>
            ))}
          </Table>
        )}
      </Card>
    </>
  );
}
