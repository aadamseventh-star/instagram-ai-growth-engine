"use client";

import { useEffect, useState } from "react";

import { Badge, Button, Card, ErrorNote, Loading, PageHeader, statusTone } from "@/components/ui";
import { useApi } from "@/lib/api";
import { pillarName, statusLabel } from "@/lib/format";
import type { ContentRow, Slot } from "@/lib/types";

const DAY_MS = 86_400_000;
const WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

function isoDate(d: Date) {
  return d.toISOString().slice(0, 10);
}

/** Monday of the week containing `d` (UTC date arithmetic on plain dates). */
function mondayOf(d: Date) {
  const day = (d.getUTCDay() + 6) % 7;
  return new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()) - day * DAY_MS);
}

export default function CalendarPage() {
  const [weekStart, setWeekStart] = useState<Date | null>(null);
  // "This week" depends on the current date, so resolve it after mount rather than during prerendering.
  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- one-time client-only initialisation
    setWeekStart(mondayOf(new Date()));
  }, []);
  const start = weekStart;
  const path = start ? `/api/calendar?start=${isoDate(start)}&end=${isoDate(new Date(start.getTime() + 6 * DAY_MS))}` : null;
  const { data, error } = useApi<{ timezone: string; slots: Slot[]; items: ContentRow[] }>(path);

  if (start === null) return <Loading />;
  if (error) return <ErrorNote message={error} />;
  if (!data) return <Loading />;

  const days = Array.from({ length: 7 }, (_, i) => new Date(start.getTime() + i * DAY_MS));
  const itemsByDay = (d: Date) => data.items.filter((it) => it.slot_at && new Intl.DateTimeFormat("en-CA", { timeZone: data.timezone }).format(new Date(it.slot_at)) === isoDate(d));
  const slotsFor = (d: Date) => data.slots.filter((s) => s.enabled && s.weekday_mask & (1 << ((d.getUTCDay() + 6) % 7)));

  return (
    <>
      <PageHeader title="Content calendar" description={`Publishing slots and scheduled Reels · times in ${data.timezone}`}
        actions={
          <div className="flex gap-2">
            <Button variant="secondary" onClick={() => setWeekStart(new Date(start.getTime() - 7 * DAY_MS))}>← Previous</Button>
            <Button variant="secondary" onClick={() => setWeekStart(mondayOf(new Date()))}>This week</Button>
            <Button variant="secondary" onClick={() => setWeekStart(new Date(start.getTime() + 7 * DAY_MS))}>Next →</Button>
          </div>
        } />
      <div className="grid grid-cols-1 gap-3 md:grid-cols-7">
        {days.map((d, i) => (
          <Card key={isoDate(d)} className="!p-3">
            <div className="mb-2 text-xs font-semibold text-slate-500">{WEEKDAYS[i]} · {isoDate(d).slice(5)}</div>
            <ul className="space-y-1.5">
              {slotsFor(d).map((s) => <li key={s.position} className="rounded bg-slate-50 px-2 py-1 text-xs text-slate-500">{s.local_time.slice(0, 5)} slot</li>)}
              {itemsByDay(d).map((it) => (
                <li key={it.id} className="rounded border border-slate-200 px-2 py-1 text-xs">
                  <div className="font-medium">{it.topic}</div>
                  <div className="text-slate-500">{pillarName(it.pillar)}</div>
                  <Badge tone={statusTone(it.status)}>{statusLabel(it.status)}</Badge>
                </li>
              ))}
            </ul>
          </Card>
        ))}
      </div>
    </>
  );
}
