import React from "react";
import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { Badge, KpiCard, EmptyState } from "@/components/ui";
import { LoginPage } from "@/pages/LoginPage";
import { AuthProvider } from "@/hooks/useAuth";
import { ToastProvider } from "@/hooks/useToast";
import { formatKwh, formatCurrency, roleLabel } from "@/utils/format";

describe("WattWise formatting utilities", () => {
  it("formats kWh and MWh accurately", () => {
    expect(formatKwh(450.25)).toContain("450.3 kWh");
    expect(formatKwh(12500)).toContain("12.5 MWh");
  });

  it("formats currency and role labels", () => {
    expect(formatCurrency(1250)).toContain("$1,250");
    expect(roleLabel("energy_analyst")).toBe("Energy Analyst");
    expect(roleLabel("super_admin")).toBe("Super Admin");
  });
});

describe("WattWise UI primitives", () => {
  it("renders KPI card with label, value, and subtext", () => {
    render(<KpiCard label="Total Consumption" value="18.2 MWh" subtext="3 buildings" icon={<span />} />);
    expect(screen.getByText("Total Consumption")).toBeInTheDocument();
    expect(screen.getByText("18.2 MWh")).toBeInTheDocument();
    expect(screen.getByText("3 buildings")).toBeInTheDocument();
  });

  it("renders Badge and EmptyState", () => {
    render(
      <>
        <Badge variant="lime">Optimal</Badge>
        <EmptyState title="No readings" description="Upload a CSV file" />
      </>
    );
    expect(screen.getByText("Optimal")).toBeInTheDocument();
    expect(screen.getByText("No readings")).toBeInTheDocument();
  });
});

describe("LoginPage", () => {
  it("renders form fields and demo role shortcuts", () => {
    render(
      <MemoryRouter>
        <ToastProvider>
          <AuthProvider>
            <LoginPage />
          </AuthProvider>
        </ToastProvider>
      </MemoryRouter>
    );
    expect(screen.getByText("Sign in to WattWise")).toBeInTheDocument();
    expect(screen.getByText("Super Admin")).toBeInTheDocument();
    expect(screen.getByText("Energy Analyst")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /sign in/i })).toBeInTheDocument();
  });
});
