"use client";

import { Badge, Card, Empty, ErrorNote, Loading, PageHeader, Table, Td, statusTone } from "@/components/ui";
import { useApi } from "@/lib/api";
import { fmtDateTime, pillarName, statusLabel } from "@/lib/format";
import type { ContentRow } from "@/lib/types";

export default function QueuePage() {
  const { data, error } = useApi<{ items: ContentRow[] }>("/api/publishing/queue");
  if (error) return <ErrorNote message={error} />;
  if (!data) return <Loading />;
  return (
    <>
      <PageHeader title="Publishing queue"
        description="Reels that passed quality control. In TEST mode they are held for review; in AUTONOMOUS mode they publish at their slot if every gate passes." />
      <Card>
        {data.items.length === 0 ? (
          <Empty title="Queue is empty">Publishing through the Instagram API is implemented in Stage 6.</Empty>
        ) : (
          <Table head={["Slot", "Reel", "Pillar", "Status", "Last error"]}>
            {data.items.map((r) => (
              <tr key={r.id}>
                <Td className="whitespace-nowrap">{fmtDateTime(r.slot_at)}</Td>
                <Td className="font-medium">{r.topic}</Td>
                <Td>{pillarName(r.pillar)}</Td>
                <Td><Badge tone={statusTone(r.status)}>{statusLabel(r.status)}</Badge></Td>
                <Td className="text-red-700">{r.last_error ?? ""}</Td>
              </tr>
            ))}
          </Table>
        )}
      </Card>
    </>
  );
}
