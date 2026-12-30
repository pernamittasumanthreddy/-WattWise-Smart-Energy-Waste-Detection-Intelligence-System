import React from "react";
import { X } from "lucide-react";

export const FilterChip: React.FC<{ label: string; onRemove: () => void }> = ({ label, onRemove }) => (
  <span className="inline-flex items-center gap-1.5 rounded-full bg-forest-900 text-ivory-50 px-3 py-1 text-xs font-medium">
    <span>{label}</span>
    <button type="button" onClick={onRemove} aria-label={`Remove ${label}`} className="text-limeaccent-400 hover:text-ivory-50">
      <X className="w-3 h-3" />
    </button>
  </span>
);
