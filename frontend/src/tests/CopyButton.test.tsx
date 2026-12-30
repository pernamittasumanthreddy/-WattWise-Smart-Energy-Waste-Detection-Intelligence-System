import React from "react";
import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { CopyButton } from "@/components/CopyButton";

describe("CopyButton", () => {
  it("renders default button label", () => {
    render(<CopyButton value="MTR-01" label="Copy ID" />);
    expect(screen.getByRole("button", { name: /copy id/i })).toBeInTheDocument();
  });
});
