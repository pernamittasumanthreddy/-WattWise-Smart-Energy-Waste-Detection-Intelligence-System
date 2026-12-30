export function sortRows<T extends Record<string, unknown>>(
  rows: T[],
  key: keyof T,
  direction: "asc" | "desc" = "asc"
): T[] {
  const factor = direction === "asc" ? 1 : -1;
  return [...rows].sort((a, b) => {
    const av = a[key];
    const bv = b[key];
    if (typeof av === "number" && typeof bv === "number") return (av - bv) * factor;
    return String(av ?? "").localeCompare(String(bv ?? "")) * factor;
  });
}

export function paginateRows<T>(rows: T[], page: number, pageSize: number): { items: T[]; totalPages: number } {
  const size = Math.max(1, pageSize);
  const totalPages = Math.max(1, Math.ceil(rows.length / size));
  const safePage = Math.max(1, Math.min(page, totalPages));
  const start = (safePage - 1) * size;
  return { items: rows.slice(start, start + size), totalPages };
}
