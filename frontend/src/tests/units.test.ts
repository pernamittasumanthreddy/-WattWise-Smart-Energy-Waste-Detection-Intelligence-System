import { describe, expect, it } from "vitest";
import { formatCo2e, formatDurationHours, formatKw } from "@/utils/units";

describe("unit formatters", () => {
  it("formats kW, CO2e, and duration cleanly", () => {
    expect(formatKw(1500)).toBe("1.50 MW");
    expect(formatCo2e(2400)).toBe("2.40 t CO2e");
    expect(formatDurationHours(26)).toBe("1d 2h");
  });
});
