import React from "react";
import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { StatDeltaPill } from "@/components/StatDeltaPill";

describe("StatDeltaPill", () => {
  it("renders signed percentages accurately", () => {
    render(<StatDeltaPill deltaPct={-12.4} />);
    expect(screen.getByText("-12.4%")).toBeInTheDocument();
  });
});
