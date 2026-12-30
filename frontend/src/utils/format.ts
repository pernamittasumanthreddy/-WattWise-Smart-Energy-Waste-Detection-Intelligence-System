export function formatKwh(val: number | string | null | undefined, digits = 1): string {
  const n = Number(val ?? 0);
  if (!Number.isFinite(n)) return "0 kWh";
  if (Math.abs(n) >= 1_000_000) return `${(n / 1_000_000).toFixed(2)} GWh`;
  if (Math.abs(n) >= 10_000) return `${(n / 1_000).toFixed(1)} MWh`;
  return `${n.toLocaleString(undefined, { maximumFractionDigits: digits })} kWh`;
}

export function formatCurrency(val: number | string | null | undefined, currency = "USD"): string {
  const n = Number(val ?? 0);
  if (!Number.isFinite(n)) return "$0";
  try {
    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: currency || "USD",
      maximumFractionDigits: n >= 1000 ? 0 : 2,
    }).format(n);
  } catch {
    return `${currency} ${n.toFixed(2)}`;
  }
}

export function formatDate(iso: string | null | undefined): string {
  if (!iso) return "—";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleDateString("en-US", { year: "numeric", month: "short", day: "numeric" });
}

export function formatDateTime(iso: string | null | undefined): string {
  if (!iso) return "—";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString("en-US", {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function roleLabel(role?: string): string {
  const map: Record<string, string> = {
    super_admin: "Super Admin",
    org_admin: "Org Admin",
    facility_manager: "Facility Manager",
    energy_analyst: "Energy Analyst",
    building_operator: "Building Operator",
  };
  return role ? map[role] || role : "Member";
}

export function cn(...classes: Array<string | false | null | undefined>): string {
  return classes.filter(Boolean).join(" ");
}

export function downloadBlob(blob: Blob, filename: string) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
