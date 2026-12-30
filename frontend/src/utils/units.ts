export function formatKw(val: number): string {
  if (!Number.isFinite(val)) return "0 kW";
  if (Math.abs(val) >= 1000) return `${(val / 1000).toFixed(2)} MW`;
  return `${val.toFixed(1)} kW`;
}

export function formatCo2e(kg: number): string {
  if (!Number.isFinite(kg)) return "0 kg CO2e";
  if (Math.abs(kg) >= 1000) return `${(kg / 1000).toFixed(2)} t CO2e`;
  return `${kg.toFixed(0)} kg CO2e`;
}

export function formatDurationHours(hours: number): string {
  if (!Number.isFinite(hours) || hours <= 0) return "0h";
  if (hours < 24) return `${hours.toFixed(1)}h`;
  const days = Math.floor(hours / 24);
  const rem = Math.round(hours % 24);
  return rem > 0 ? `${days}d ${rem}h` : `${days}d`;
}
