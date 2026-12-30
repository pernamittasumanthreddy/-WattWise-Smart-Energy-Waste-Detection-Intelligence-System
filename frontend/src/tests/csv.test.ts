import { describe, expect, it } from "vitest";
import { escapeCsvCell, rowsToCsv } from "@/utils/csv";

describe("CSV serializer", () => {
  it("escapes formula prefixes and commas", () => {
    expect(escapeCsvCell("=SUM(A1)")).toBe("'=SUM(A1)");
    expect(escapeCsvCell("Austin, TX")).toBe('"Austin, TX"');
    expect(rowsToCsv(["A", "B"], [[1, "x"]])).toBe("A,B\n1,x");
  });
});
