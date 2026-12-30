import React, { useEffect, useState } from "react";
import { Flame, RefreshCw } from "lucide-react";
import { api, extractApiError } from "@/services/api";
import { useAuth } from "@/hooks/useAuth";
import { useToast } from "@/hooks/useToast";
import { WasteFinding } from "@/types";
import { formatCurrency, formatDate, formatKwh } from "@/utils/format";
import { Badge, Button, Card, EmptyState, PageHeader, Select, severityVariant, statusVariant } from "@/components/ui";

export const WastagePage: React.FC = () => {
  const { hasRole } = useAuth();
  const canScan = hasRole("super_admin", "org_admin", "facility_manager", "energy_analyst");
  const toast = useToast();

  const [items, setItems] = useState<WasteFinding[]>([]);
  const [classification, setClassification] = useState("");
  const [scanning, setScanning] = useState(false);

  const load = async () => {
    try {
      const params: Record<string, string> = { page_size: "60" };
      if (classification) params.classification = classification;
      const { data } = await api.get("/anomalies/waste/", { params });
      setItems(data.results || []);
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  useEffect(() => {
    load();
  }, [classification]);

  const runScan = async () => {
    setScanning(true);
    try {
      const { data } = await api.post("/anomalies/waste/scan/", {});
      toast.push(`Waste scan complete: ${data.created_count} findings updated across ${data.buildings_scanned} building(s).`, "success");
      load();
    } catch (err) {
      toast.push(extractApiError(err), "error");
    } finally {
      setScanning(false);
    }
  };

  const updateStatus = async (id: number, status: string) => {
    try {
      await api.post(`/anomalies/waste/${id}/update_status/`, { status });
      toast.push(`Finding marked as ${status}.`, "success");
      load();
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Energy Wastage Findings"
        subtitle="Clear separation between confirmed waste and possible waste requiring physical inspection."
        actions={
          canScan ? (
            <Button variant="lime" onClick={runScan} disabled={scanning}>
              <RefreshCw className={`w-4 h-4 ${scanning ? "animate-spin" : ""}`} /> Scan for Wastage
            </Button>
          ) : null
        }
      />

      <Card className="p-4 max-w-xs">
        <Select label="Classification" value={classification} onChange={(e) => setClassification(e.target.value)}>
          <option value="">All Findings</option>
          <option value="confirmed_waste">Confirmed Waste</option>
          <option value="possible_waste">Possible Waste (Requires Inspection)</option>
        </Select>
      </Card>

      {items.length === 0 ? (
        <EmptyState icon={<Flame className="w-6 h-6" />} title="No waste findings" description="Click Scan for Wastage to analyze off-hours, overnight, weekend, and equipment patterns." />
      ) : (
        <div className="grid md:grid-cols-2 gap-4">
          {items.map((w) => (
            <Card key={w.id} className="p-5 flex flex-col justify-between gap-4">
              <div className="space-y-2">
                <div className="flex flex-wrap gap-1.5 items-center">
                  <Badge variant={w.classification === "confirmed_waste" ? "danger" : "warning"}>
                    {w.classification === "confirmed_waste" ? "Confirmed Waste" : "Possible Waste"}
                  </Badge>
                  <Badge variant={severityVariant(w.severity)} className="uppercase">{w.severity}</Badge>
                  <Badge variant={statusVariant(w.status)} className="capitalize">{w.status}</Badge>
                </div>
                <h3 className="font-display font-bold text-base text-forest-900">{w.pattern_label}</h3>
                <p className="text-xs text-sage-500">
                  {w.building_name} {w.equipment_name ? `· ${w.equipment_name}` : ""} · Detected {formatDate(w.detected_date)}
                </p>
                <p className="text-xs text-charcoal-700 leading-relaxed">{w.evidence_summary}</p>
                <div className="grid grid-cols-3 gap-2 rounded-xl bg-ivory-50 border border-sage-200/70 p-3 text-xs tabular-nums">
                  <div><p className="text-[10px] text-sage-500">Observed</p><p className="font-bold">{formatKwh(w.observed_kwh)}</p></div>
                  <div><p className="text-[10px] text-sage-500">Excess</p><p className="font-bold text-red-600">{formatKwh(w.estimated_excess_kwh)}</p></div>
                  <div><p className="text-[10px] text-sage-500">Est. Cost</p><p className="font-bold text-forest-900">{formatCurrency(w.estimated_excess_cost)}</p></div>
                </div>
                <p className="text-xs text-forest-800"><strong>Suggested check:</strong> {w.suggested_investigation}</p>
              </div>
              <div className="flex flex-wrap gap-2 pt-2 border-t border-sage-100">
                <Button variant="secondary" size="sm" onClick={() => updateStatus(w.id, "confirmed")}>Confirm Waste</Button>
                <Button variant="primary" size="sm" onClick={() => updateStatus(w.id, "resolved")}>Resolve</Button>
                <Button variant="ghost" size="sm" onClick={() => updateStatus(w.id, "dismissed")}>Dismiss</Button>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
};
