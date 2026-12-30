import React, { useState } from "react";
import { Check, Copy } from "lucide-react";

export const CopyButton: React.FC<{ value: string; label?: string }> = ({ value, label = "Copy" }) => {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard?.writeText(value);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      setCopied(false);
    }
  };

  return (
    <button
      type="button"
      onClick={handleCopy}
      className="inline-flex items-center gap-1.5 rounded-lg border border-sage-200 bg-white px-2.5 py-1 text-xs font-medium text-forest-900 hover:bg-ivory-50 transition"
    >
      {copied ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5 text-sage-500" />}
      {copied ? "Copied" : label}
    </button>
  );
};
