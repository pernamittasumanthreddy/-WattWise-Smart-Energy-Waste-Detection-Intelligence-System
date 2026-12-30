import React, { useEffect, useState } from "react";
import { Lightbulb, Sparkles } from "lucide-react";
import { api, extractApiError } from "@/services/api";
import { useAuth } from "@/hooks/useAuth";
import { useToast } from "@/hooks/useToast";
import { Recommendation } from "@/types";
import { formatCurrency, formatKwh } from "@/utils/format";
import { Badge, Button, Card, EmptyState, PageHeader, Select, severityVariant, statusVariant } from "@/components/ui";

export const RecommendationsPage: React.FC = () => {
  const { hasRole } = useAuth();
  const canGenerate = hasRole("super_admin", "org_admin", "facility_manager", "energy_analyst");
  const toast = useToast();
  const [items, setItems] = useState<Recommendation[]>([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [generating, setGenerating] = useState(false);

  const load = async () => {
    try {
      const params: Record<string, string> = { page_size: "60" };
      if (statusFilter) params.status = statusFilter;
      const { data } = await api.get("/recommendations/", { params });
      setItems(data.results || []);
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  useEffect(() => {
    load();
  }, [statusFilter]);

  const generate = async () => {
    setGenerating(true);
    try {
      const { data } = await api.post("/recommendations/generate/", {});
      toast.push(`Generated/updated ${data.created_or_updated} recommendations from recorded data.`, "success");
      load();
    } catch (err) {
      toast.push(extractApiError(err), "error");
    } finally {
      setGenerating(false);
    }
  };

  const setStatus = async (id: number, status: string) => {
    try {
      await api.patch(`/recommendations/${id}/`, { status });
      toast.push(`Recommendation marked ${status.replace("_", " ")}.`, "success");
      load();
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Energy-Saving Recommendations"
        subtitle="Actionable savings proposals derived from recorded readings, waste patterns, and configured electricity tariffs. All monetary values are estimates."
        actions={
          canGenerate ? (
            <Button variant="lime" onClick={generate} disabled={generating}>
              <Sparkles className="w-4 h-4" /> {generating ? "Generating..." : "Generate Recommendations"}
            </Button>
          ) : null
        }
      />

      <Card className="p-4 max-w-xs">
        <Select label="Status" value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
          <option value="">All Statuses</option>
          <option value="proposed">Proposed</option>
          <option value="accepted">Accepted</option>
          <option value="in_progress">In Progress</option>
          <option value="implemented">Implemented</option>
          <option value="dismissed">Dismissed</option>
        </Select>
      </Card>

      {items.length === 0 ? (
        <EmptyState icon={<Lightbulb className="w-6 h-6" />} title="No recommendations yet" description="Click Generate Recommendations to analyze your consumption patterns and estimate savings." />
      ) : (
        <div className="space-y-4">
          {items.map((r) => (
            <Card key={r.id} className="p-5">
              <div className="flex flex-col lg:flex-row lg:items-start justify-between gap-4">
                <div className="space-y-2 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <Badge variant={severityVariant(r.priority)} className="uppercase">{r.priority} priority</Badge>
                    <Badge variant="muted" className="capitalize">{r.difficulty} difficulty</Badge>
                    <Badge variant={statusVariant(r.status)} className="capitalize">{r.status.replace("_", " ")}</Badge>
                    <Badge variant="default">{r.category}</Badge>
                  </div>
                  <h3 className="font-display font-bold text-lg text-forest-900">{r.title}</h3>
                  <p className="text-xs text-sage-500">{r.building_name} {r.equipment_name ? `· ${r.equipment_name}` : ""}</p>
                  <div className="grid sm:grid-cols-2 gap-3 text-xs pt-1">
                    <div className="rounded-xl bg-ivory-50 p-3 border border-sage-200/70">
                      <p className="font-semibold text-forest-900 mb-1">Problem Detected</p>
                      <p className="text-charcoal-700">{r.problem_detected}</p>
                    </div>
                    <div className="rounded-xl bg-sage-100/70 p-3 border border-sage-200/70">
                      <p className="font-semibold text-forest-900 mb-1">Suggested Action</p>
                      <p className="text-charcoal-700">{r.suggested_action}</p>
                    </div>
                  </div>
                  <p className="text-[11px] text-sage-500 italic">Estimate assumptions: {r.assumptions}</p>
                </div>

                <div className="lg:w-56 shrink-0 flex flex-col justify-between gap-3 rounded-2xl bg-forest-900 text-ivory-50 p-4">
                  <div>
                    <p className="text-[10px] uppercase tracking-wider text-sage-300">Estimated Savings</p>
                    <p className="font-display text-2xl font-bold text-limeaccent-400 tabular-nums">{formatCurrency(r.estimated_cost_savings, r.currency)}</p>
                    <p className="text-xs text-ivory-100 tabular-nums">{formatKwh(r.estimated_kwh_savings)}</p>
                  </div>
                  <Select
                    value={r.status}
                    onChange={(e) => setStatus(r.id, e.target.value)}
                    className="bg-forest-800 border-forest-700 text-ivory-50 text-xs py-1.5"
                  >
                    <option value="proposed">Proposed</option>
                    <option value="accepted">Accepted</option>
                    <option value="in_progress">In Progress</option>
                    <option value="implemented">Implemented</option>
                    <option value="dismissed">Dismissed</option>
                  </Select>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
};
