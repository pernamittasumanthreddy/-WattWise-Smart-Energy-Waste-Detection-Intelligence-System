import { describe, expect, it, vi } from "vitest";
import { fireEvent, renderHook } from "@testing-library/react";
import { useKeyboardShortcut } from "@/hooks/useKeyboardShortcut";

describe("useKeyboardShortcut", () => {
  it("invokes handler on matching key", () => {
    const cb = vi.fn();
    renderHook(() => useKeyboardShortcut("Escape", cb));
    fireEvent.keyDown(window, { key: "Escape" });
    expect(cb).toHaveBeenCalledTimes(1);
  });
});
