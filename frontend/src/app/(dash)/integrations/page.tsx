"use client";

import { Badge, Card, ErrorNote, Loading, PageHeader, Table, Td, statusTone } from "@/components/ui";
import { useApi } from "@/lib/api";
import { fmtDateTime } from "@/lib/format";

interface Item {
  provider: string; label: string; implemented_in_stage: number; credentials_present: boolean; status: string;
  account_ref: string | null; last_checked_at: string | null; last_error: string | null;
}

export default function IntegrationsPage() {
  const { data, error } = useApi<{ items: Item[]; note: string }>("/api/integrations");
  if (error) return <ErrorNote message={error} />;
  if (!data) return <Loading />;
  return (
    <>
      <PageHeader title="Integrations" description={data.note} />
      <Card>
        <Table head={["Service", "Status", "Credentials", "Account", "Last verified", "Last error", "Stage"]}>
          {data.items.map((i) => (
            <tr key={i.provider}>
              <Td className="font-medium">{i.label}</Td>
              <Td><Badge tone={statusTone(i.status)}>{i.status.replaceAll("_", " ")}</Badge></Td>
              <Td>{i.credentials_present ? "present" : "missing"}</Td>
              <Td>{i.account_ref ?? "—"}</Td>
              <Td className="whitespace-nowrap">{fmtDateTime(i.last_checked_at)}</Td>
              <Td className="text-red-700">{i.last_error ?? ""}</Td>
              <Td className="text-slate-500">{i.implemented_in_stage}</Td>
            </tr>
          ))}
        </Table>
        <p className="mt-4 text-xs text-slate-500">
          Credentials are configured on the server (.env), never in the browser. Instagram is connected through Meta OAuth from this page once Stage 6 is complete.
        </p>
      </Card>
    </>
  );
}
