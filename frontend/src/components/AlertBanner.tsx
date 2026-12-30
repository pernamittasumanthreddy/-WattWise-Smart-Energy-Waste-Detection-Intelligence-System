import React from "react";
import { AlertCircle, CheckCircle2, Info, X } from "lucide-react";
import { cn } from "@/utils/format";

export const AlertBanner: React.FC<{
  variant?: "info" | "warning" | "danger" | "success";
  title?: string;
  children: React.ReactNode;
  onDismiss?: () => void;
}> = ({ variant = "info", title, children, onDismiss }) => {
  const styles = {
    info: "bg-sage-100 border-sage-200 text-forest-900",
    warning: "bg-amber-50 border-amber-200 text-amber-900",
    danger: "bg-red-50 border-red-200 text-red-900",
    success: "bg-emerald-50 border-emerald-200 text-emerald-900",
  };
  const Icon = variant === "success" ? CheckCircle2 : variant === "info" ? Info : AlertCircle;
  return (
    <div role="alert" className={cn("flex items-start gap-2.5 rounded-2xl border px-4 py-3 text-xs", styles[variant])}>
      <Icon className="w-4 h-4 mt-0.5 shrink-0" />
      <div className="flex-1">
        {title && <p className="font-semibold mb-0.5">{title}</p>}
        <div>{children}</div>
      </div>
      {onDismiss && (
        <button onClick={onDismiss} aria-label="Dismiss alert" className="opacity-60 hover:opacity-100">
          <X className="w-4 h-4" />
        </button>
      )}
    </div>
  );
};
