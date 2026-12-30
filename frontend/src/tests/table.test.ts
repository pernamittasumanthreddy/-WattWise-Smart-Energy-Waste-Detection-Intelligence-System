import { describe, expect, it } from "vitest";
import { paginateRows, sortRows } from "@/utils/table";

describe("table helpers", () => {
  const data = [
    { name: "C", kwh: 30 },
    { name: "A", kwh: 10 },
    { name: "B", kwh: 20 },
  ];
  it("sorts and paginates without mutating input", () => {
    expect(sortRows(data, "kwh", "asc")[0].name).toBe("A");
    expect(sortRows(data, "kwh", "desc")[0].name).toBe("C");
    const page = paginateRows(data, 2, 2);
    expect(page.totalPages).toBe(2);
    expect(page.items).toHaveLength(1);
  });
});
