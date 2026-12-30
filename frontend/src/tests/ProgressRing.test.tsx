import React from "react";
import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { ProgressRing } from "@/components/ProgressRing";

describe("ProgressRing", () => {
  it("clamps score and sets aria-valuenow", () => {
    render(<ProgressRing value={87.4} label="Efficiency" />);
    expect(screen.getByText("87")).toBeInTheDocument();
    expect(screen.getByRole("progressbar")).toHaveAttribute("aria-valuenow", "87");
  });
});
