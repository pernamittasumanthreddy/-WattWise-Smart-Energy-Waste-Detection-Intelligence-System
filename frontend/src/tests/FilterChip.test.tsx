import React from "react";
import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { FilterChip } from "@/components/FilterChip";

describe("FilterChip", () => {
  it("fires remove handler", () => {
    const onRemove = vi.fn();
    render(<FilterChip label="High Severity" onRemove={onRemove} />);
    fireEvent.click(screen.getByRole("button", { name: /remove high severity/i }));
    expect(onRemove).toHaveBeenCalledTimes(1);
  });
});
