import React from "react";
import { describe, expect, it, vi } from "vitest";
import { act, render, renderHook, screen } from "@testing-library/react";
import { ErrorBoundary } from "@/components/ErrorBoundary";
import { useDebounce } from "@/hooks/useDebounce";
import { severityVariant, statusVariant } from "@/components/ui";

const BrokenComponent: React.FC = () => {
  throw new Error("Simulated chart failure");
};

describe("ErrorBoundary", () => {
  it("catches render errors and displays fallback recovery UI", () => {
    const spy = vi.spyOn(console, "error").mockImplementation(() => {});
    render(
      <ErrorBoundary>
        <BrokenComponent />
      </ErrorBoundary>
    );
    expect(screen.getByText("Something went wrong")).toBeInTheDocument();
    expect(screen.getByText("Simulated chart failure")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /try again/i })).toBeInTheDocument();
    spy.mockRestore();
  });
});

describe("useDebounce", () => {
  it("delays updating value until timeout elapses", () => {
    vi.useFakeTimers();
    const { result, rerender } = renderHook(({ v }) => useDebounce(v, 250), {
      initialProps: { v: "eco" },
    });
    expect(result.current).toBe("eco");
    rerender({ v: "ecotower" });
    expect(result.current).toBe("eco");
    act(() => {
      vi.advanceTimersByTime(260);
    });
    expect(result.current).toBe("ecotower");
    vi.useRealTimers();
  });
});

describe("Status and severity badge variants", () => {
  it("maps critical/high to danger and resolved/implemented to success", () => {
    expect(severityVariant("critical")).toBe("danger");
    expect(severityVariant("medium")).toBe("warning");
    expect(statusVariant("resolved")).toBe("success");
    expect(statusVariant("false_positive")).toBe("muted");
  });
});
