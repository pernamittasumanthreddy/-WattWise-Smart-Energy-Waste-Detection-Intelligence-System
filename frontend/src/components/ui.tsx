import React from "react";
import { motion } from "framer-motion";
import { AlertTriangle, Inbox, X } from "lucide-react";
import { cn } from "@/utils/format";

export const Logo: React.FC<{ dark?: boolean; compact?: boolean }> = ({ dark = false, compact = false }) => (
  <div className="flex items-center gap-2.5 select-none">
    <div
      className={cn(
        "flex h-9 w-9 items-center justify-center rounded-xl shrink-0",
        dark ? "bg-limeaccent-400 text-forest-950" : "bg-forest-900 text-limeaccent-400"
      )}
    >
      <svg viewBox="0 0 24 24" className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
        <path d="M13 2L4 14h7l-1 8 10-12h-7l0-8z" />
      </svg>
    </div>
    {!compact && (
      <div className="flex flex-col leading-none">
        <span className={cn("font-display font-bold tracking-tight text-lg", dark ? "text-ivory-50" : "text-forest-900")}>
          Watt<span className={dark ? "text-limeaccent-400" : "text-forest-600"}>Wise</span>
        </span>
        <span className={cn("text-[10px] tracking-[0.16em] uppercase mt-0.5", dark ? "text-sage-300" : "text-sage-500")}>
          Energy Intelligence
        </span>
      </div>
    )}
  </div>
);

export const Badge: React.FC<{
  children: React.ReactNode;
  variant?: "default" | "success" | "warning" | "danger" | "lime" | "dark" | "muted";
  className?: string;
}> = ({ children, variant = "default", className }) => {
  const styles: Record<string, string> = {
    default: "bg-sage-100 text-forest-800 border-sage-200",
    success: "bg-emerald-50 text-emerald-800 border-emerald-200",
    warning: "bg-amber-50 text-amber-800 border-amber-200",
    danger: "bg-red-50 text-red-700 border-red-200",
    lime: "bg-limeaccent-400/25 text-forest-900 border-limeaccent-600/30",
    dark: "bg-forest-900 text-limeaccent-400 border-forest-800",
    muted: "bg-ivory-200 text-charcoal-700 border-sage-200",
  };
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-medium whitespace-nowrap",
        styles[variant],
        className
      )}
    >
      {children}
    </span>
  );
};

export function severityVariant(severity?: string): "danger" | "warning" | "default" | "muted" {
  switch (severity) {
    case "critical":
    case "high":
      return "danger";
    case "medium":
      return "warning";
    case "low":
      return "default";
    default:
      return "muted";
  }
}

export function statusVariant(status?: string): "success" | "warning" | "danger" | "lime" | "muted" | "default" {
  switch (status) {
    case "completed":
    case "resolved":
    case "implemented":
    case "active":
      return "success";
    case "in_progress":
    case "investigating":
    case "accepted":
      return "lime";
    case "pending":
    case "proposed":
    case "on_hold":
    case "open":
      return "warning";
    case "failed":
    case "critical":
    case "cancelled":
      return "danger";
    case "false_positive":
    case "dismissed":
    case "decommissioned":
      return "muted";
    default:
      return "default";
  }
}

export const Button: React.FC<
  React.ButtonHTMLAttributes<HTMLButtonElement> & {
    variant?: "primary" | "secondary" | "lime" | "ghost" | "danger";
    size?: "sm" | "md" | "lg";
  }
> = ({ variant = "primary", size = "md", className, ...props }) => {
  const base =
    "inline-flex items-center justify-center gap-2 rounded-xl font-medium transition-all duration-150 focus:outline-none focus:ring-2 focus:ring-limeaccent-400 focus:ring-offset-1 disabled:opacity-50 disabled:cursor-not-allowed active:scale-[0.98]";
  const variants = {
    primary: "bg-forest-900 text-ivory-50 hover:bg-forest-800 shadow-soft",
    secondary: "bg-white text-charcoal-900 border border-sage-200 hover:bg-ivory-50 hover:border-sage-300",
    lime: "bg-limeaccent-400 text-forest-950 hover:bg-limeaccent-300 font-semibold shadow-lime",
    ghost: "text-charcoal-700 hover:bg-sage-100 hover:text-forest-900",
    danger: "bg-red-600 text-white hover:bg-red-700",
  };
  const sizes = {
    sm: "text-xs px-3 py-1.5",
    md: "text-sm px-4 py-2",
    lg: "text-sm px-6 py-3",
  };
  return <button className={cn(base, variants[variant], sizes[size], className)} {...props} />;
};

export const Card: React.FC<{
  children: React.ReactNode;
  className?: string;
}> = ({ children, className }) => (
  <div className={cn("rounded-2xl bg-white border border-sage-200/80 shadow-soft", className)}>
    {children}
  </div>
);

export const KpiCard: React.FC<{
  label: string;
  value: string;
  subtext?: string;
  icon: React.ReactNode;
  accent?: boolean;
  badge?: React.ReactNode;
}> = ({ label, value, subtext, icon, accent, badge }) => (
  <div
    className={cn(
      "rounded-2xl border p-5 transition-all hover:shadow-elevated",
      accent
        ? "bg-forest-900 text-ivory-50 border-forest-800"
        : "bg-white text-charcoal-900 border-sage-200/80 shadow-soft"
    )}
  >
    <div className="flex items-start justify-between gap-3">
      <div
        className={cn(
          "flex h-10 w-10 items-center justify-center rounded-xl",
          accent ? "bg-limeaccent-400/20 text-limeaccent-400" : "bg-sage-100 text-forest-800"
        )}
      >
        {icon}
      </div>
      {badge}
    </div>
    <p className={cn("mt-4 text-xs font-medium uppercase tracking-wider", accent ? "text-sage-300" : "text-sage-500")}>
      {label}
    </p>
    <p className="mt-1 font-display text-2xl font-bold tracking-tight tabular-nums">{value}</p>
    {subtext && (
      <p className={cn("mt-1.5 text-xs", accent ? "text-sage-300" : "text-sage-500")}>{subtext}</p>
    )}
  </div>
);

export const PageHeader: React.FC<{
  title: string;
  subtitle?: string;
  actions?: React.ReactNode;
  badge?: React.ReactNode;
}> = ({ title, subtitle, actions, badge }) => (
  <div className="flex flex-col sm:flex-row sm:items-end sm:justify-between gap-4 mb-6">
    <div>
      <div className="flex items-center gap-2.5 flex-wrap">
        <h1 className="font-display text-2xl sm:text-3xl font-bold tracking-tight text-forest-900">
          {title}
        </h1>
        {badge}
      </div>
      {subtitle && <p className="mt-1 text-sm text-sage-600 max-w-2xl">{subtitle}</p>}
    </div>
    {actions && <div className="flex items-center gap-2.5 flex-wrap">{actions}</div>}
  </div>
);

export const SkeletonBlock: React.FC<{ className?: string }> = ({ className }) => (
  <div className={cn("animate-pulse rounded-xl bg-sage-200/60", className)} />
);

export const EmptyState: React.FC<{
  title: string;
  description: string;
  action?: React.ReactNode;
  icon?: React.ReactNode;
}> = ({ title, description, action, icon }) => (
  <div className="flex flex-col items-center justify-center text-center py-14 px-6 rounded-2xl border border-dashed border-sage-300 bg-ivory-50">
    <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-sage-100 text-forest-700 mb-3">
      {icon || <Inbox className="w-6 h-6" />}
    </div>
    <h3 className="font-display font-semibold text-forest-900 text-base">{title}</h3>
    <p className="mt-1 text-sm text-sage-600 max-w-md">{description}</p>
    {action && <div className="mt-4">{action}</div>}
  </div>
);

export const Modal: React.FC<{
  open: boolean;
  title: string;
  onClose: () => void;
  children: React.ReactNode;
  wide?: boolean;
}> = ({ open, title, onClose, children, wide }) => {
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-forest-950/60 backdrop-blur-sm">
      <motion.div
        initial={{ opacity: 0, scale: 0.96, y: 12 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        className={cn(
          "relative w-full max-h-[90vh] overflow-y-auto rounded-2xl bg-white shadow-elevated border border-sage-200",
          wide ? "max-w-3xl" : "max-w-lg"
        )}
      >
        <div className="sticky top-0 z-10 flex items-center justify-between px-6 py-4 bg-white border-b border-sage-200">
          <h2 className="font-display text-lg font-bold text-forest-900">{title}</h2>
          <button
            onClick={onClose}
            className="rounded-lg p-1.5 text-sage-500 hover:bg-sage-100 hover:text-forest-900"
            aria-label="Close modal"
          >
            <X className="w-5 h-5" />
          </button>
        </div>
        <div className="p-6">{children}</div>
      </motion.div>
    </div>
  );
};

export const ConfirmDialog: React.FC<{
  open: boolean;
  title: string;
  message: string;
  confirmLabel?: string;
  onConfirm: () => void;
  onCancel: () => void;
}> = ({ open, title, message, confirmLabel = "Confirm", onConfirm, onCancel }) => (
  <Modal open={open} title={title} onClose={onCancel}>
    <div className="flex gap-3">
      <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-red-50 text-red-600 shrink-0">
        <AlertTriangle className="w-5 h-5" />
      </div>
      <p className="text-sm text-charcoal-700 leading-relaxed">{message}</p>
    </div>
    <div className="mt-6 flex justify-end gap-2">
      <Button variant="secondary" onClick={onCancel}>
        Cancel
      </Button>
      <Button variant="danger" onClick={onConfirm}>
        {confirmLabel}
      </Button>
    </div>
  </Modal>
);

export const Input = React.forwardRef<
  HTMLInputElement,
  React.InputHTMLAttributes<HTMLInputElement> & { label?: string; error?: string }
>(({ label, error, className, ...props }, ref) => (
  <label className="block space-y-1.5">
    {label && <span className="text-xs font-semibold text-charcoal-800">{label}</span>}
    <input
      ref={ref}
      className={cn(
        "w-full rounded-xl border border-sage-200 bg-ivory-50/50 px-3.5 py-2 text-sm text-charcoal-900 placeholder:text-sage-400 focus:border-forest-600 focus:bg-white focus:outline-none focus:ring-2 focus:ring-limeaccent-400/50 transition",
        error && "border-red-400",
        className
      )}
      {...props}
    />
    {error && <span className="text-xs text-red-600">{error}</span>}
  </label>
));
Input.displayName = "Input";

export const Select = React.forwardRef<
  HTMLSelectElement,
  React.SelectHTMLAttributes<HTMLSelectElement> & { label?: string; error?: string }
>(({ label, error, className, children, ...props }, ref) => (
  <label className="block space-y-1.5">
    {label && <span className="text-xs font-semibold text-charcoal-800">{label}</span>}
    <select
      ref={ref}
      className={cn(
        "w-full rounded-xl border border-sage-200 bg-ivory-50/50 px-3.5 py-2 text-sm text-charcoal-900 focus:border-forest-600 focus:bg-white focus:outline-none focus:ring-2 focus:ring-limeaccent-400/50 transition",
        error && "border-red-400",
        className
      )}
      {...props}
    >
      {children}
    </select>
    {error && <span className="text-xs text-red-600">{error}</span>}
  </label>
));
Select.displayName = "Select";

export const Textarea = React.forwardRef<
  HTMLTextAreaElement,
  React.TextareaHTMLAttributes<HTMLTextAreaElement> & { label?: string; error?: string }
>(({ label, error, className, ...props }, ref) => (
  <label className="block space-y-1.5">
    {label && <span className="text-xs font-semibold text-charcoal-800">{label}</span>}
    <textarea
      ref={ref}
      className={cn(
        "w-full rounded-xl border border-sage-200 bg-ivory-50/50 px-3.5 py-2 text-sm text-charcoal-900 placeholder:text-sage-400 focus:border-forest-600 focus:bg-white focus:outline-none focus:ring-2 focus:ring-limeaccent-400/50 transition",
        error && "border-red-400",
        className
      )}
      rows={3}
      {...props}
    />
    {error && <span className="text-xs text-red-600">{error}</span>}
  </label>
));
Textarea.displayName = "Textarea";
