export type RangePreset = "7d" | "30d" | "mtd" | "ytd";

function toIsoDate(d: Date): string {
  return d.toISOString().slice(0, 10);
}

export function computeDateRange(preset: RangePreset, now: Date = new Date()): { start: string; end: string } {
  const end = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate()));
  const start = new Date(end.getTime());
  if (preset === "7d") start.setUTCDate(end.getUTCDate() - 6);
  else if (preset === "30d") start.setUTCDate(end.getUTCDate() - 29);
  else if (preset === "mtd") start.setUTCDate(1);
  else if (preset === "ytd") {
    start.setUTCMonth(0);
    start.setUTCDate(1);
  }
  return { start: toIsoDate(start), end: toIsoDate(end) };
}
