import React from "react";
import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { PaginationBar } from "@/components/PaginationBar";

describe("PaginationBar", () => {
  it("disables prev on page 1 and advances on next click", () => {
    const onChange = vi.fn();
    render(<PaginationBar page={1} totalPages={3} onPageChange={onChange} />);
    expect(screen.getByRole("button", { name: /prev/i })).toBeDisabled();
    fireEvent.click(screen.getByRole("button", { name: /next/i }));
    expect(onChange).toHaveBeenCalledWith(2);
  });
});
