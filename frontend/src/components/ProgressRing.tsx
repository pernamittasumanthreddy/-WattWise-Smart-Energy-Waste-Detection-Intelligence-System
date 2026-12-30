import React from "react";

export const ProgressRing: React.FC<{ value: number; size?: number; label?: string }> = ({
  value,
  size = 88,
  label,
}) => {
  const clamped = Math.max(0, Math.min(100, value));
  const stroke = 8;
  const radius = (size - stroke) / 2;
  const circ = 2 * Math.PI * radius;
  const offset = circ - (clamped / 100) * circ;
  const color = clamped >= 80 ? "#78B51A" : clamped >= 60 ? "#D97706" : "#DC2626";
  return (
    <div className="inline-flex flex-col items-center gap-1" role="progressbar" aria-valuenow={Math.round(clamped)} aria-valuemin={0} aria-valuemax={100}>
      <div className="relative" style={{ width: size, height: size }}>
        <svg width={size} height={size} className="-rotate-90">
          <circle cx={size / 2} cy={size / 2} r={radius} fill="none" stroke="#DCE5DD" strokeWidth={stroke} />
          <circle cx={size / 2} cy={size / 2} r={radius} fill="none" stroke={color} strokeWidth={stroke} strokeDasharray={circ} strokeDashoffset={offset} strokeLinecap="round" />
        </svg>
        <span className="absolute inset-0 flex items-center justify-center font-display text-lg font-bold text-forest-900 tabular-nums">
          {Math.round(clamped)}
        </span>
      </div>
      {label && <span className="text-[11px] font-medium text-sage-600">{label}</span>}
    </div>
  );
};
