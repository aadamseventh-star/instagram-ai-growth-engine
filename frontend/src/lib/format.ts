const PILLAR_NAMES: Record<string, string> = {
  science: "Science & Curiosity",
  ai_tech: "AI & Technology",
  economics: "Economics & Business",
  engineering_history: "Engineering & History",
  psychology: "Psychology & Behaviour",
};

export const pillarName = (key: string) => PILLAR_NAMES[key] ?? key;

export function fmtNumber(n: number | null | undefined): string {
  if (n === null || n === undefined) return "—";
  return new Intl.NumberFormat("en", { notation: n >= 100_000 ? "compact" : "standard", maximumFractionDigits: 1 }).format(n);
}

export function fmtUsd(n: number | string | null | undefined): string {
  if (n === null || n === undefined || n === "") return "—";
  return new Intl.NumberFormat("en", { style: "currency", currency: "USD", maximumFractionDigits: 2 }).format(Number(n));
}

export function fmtDateTime(iso: string | null | undefined, timeZone?: string): string {
  if (!iso) return "—";
  return new Intl.DateTimeFormat("en-GB", {
    dateStyle: "medium",
    timeStyle: "short",
    timeZone,
  }).format(new Date(iso));
}

export function statusLabel(s: string): string {
  return s.replaceAll("_", " ");
}
