import { describe, expect, it } from "vitest";
import { computeDateRange } from "@/utils/dateRanges";

describe("computeDateRange", () => {
  const ref = new Date("2026-12-15T12:00:00Z");
  it("computes presets deterministically", () => {
    expect(computeDateRange("7d", ref)).toEqual({ start: "2026-12-09", end: "2026-12-15" });
    expect(computeDateRange("mtd", ref)).toEqual({ start: "2026-12-01", end: "2026-12-15" });
    expect(computeDateRange("ytd", ref)).toEqual({ start: "2026-01-01", end: "2026-12-15" });
  });
});
