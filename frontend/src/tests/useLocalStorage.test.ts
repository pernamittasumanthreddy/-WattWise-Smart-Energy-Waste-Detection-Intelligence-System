import { describe, expect, it } from "vitest";
import { act, renderHook } from "@testing-library/react";
import { useLocalStorage } from "@/hooks/useLocalStorage";

describe("useLocalStorage", () => {
  it("reads initial value and persists updates", () => {
    const { result } = renderHook(() => useLocalStorage("ww_test_key", false));
    expect(result.current[0]).toBe(false);
    act(() => result.current[1](true));
    expect(result.current[0]).toBe(true);
    expect(window.localStorage.getItem("ww_test_key")).toBe("true");
  });
});
