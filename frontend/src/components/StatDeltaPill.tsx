import React from "react";
import { ArrowDownRight, ArrowUpRight, Minus } from "lucide-react";
import { cn } from "@/utils/format";

export const StatDeltaPill: React.FC<{
  deltaPct: number;
  lowerIsBetter?: boolean;
  className?: string;
}> = ({ deltaPct, lowerIsBetter = true, className }) => {
  const isZero = Math.abs(deltaPct) < 0.05;
  const isGood = lowerIsBetter ? deltaPct < 0 : deltaPct > 0;
  const Icon = isZero ? Minus : deltaPct > 0 ? ArrowUpRight : ArrowDownRight;
  const tone = isZero
    ? "bg-sage-100 text-sage-600 border-sage-200"
    : isGood
    ? "bg-emerald-50 text-emerald-700 border-emerald-200"
    : "bg-red-50 text-red-700 border-red-200";
  return (
    <span className={cn("inline-flex items-center gap-0.5 rounded-full border px-2 py-0.5 text-[11px] font-semibold tabular-nums", tone, className)}>
      <Icon className="w-3 h-3" />
      {deltaPct > 0 ? "+" : ""}
      {deltaPct.toFixed(1)}%
    </span>
  );
};
