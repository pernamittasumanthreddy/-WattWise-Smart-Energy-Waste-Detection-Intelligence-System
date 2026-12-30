import React from "react";
import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { AlertBanner } from "@/components/AlertBanner";

describe("AlertBanner", () => {
  it("renders alert text and triggers dismiss handler", () => {
    const onDismiss = vi.fn();
    render(<AlertBanner variant="warning" title="Drift" onDismiss={onDismiss}>Retrain recommended</AlertBanner>);
    expect(screen.getByRole("alert")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /dismiss/i }));
    expect(onDismiss).toHaveBeenCalledTimes(1);
  });
});
