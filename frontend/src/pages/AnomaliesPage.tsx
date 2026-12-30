import React, { useEffect, useState } from "react";
import { AlertTriangle, CheckCircle2, Info, Play, Wrench } from "lucide-react";
import { api, extractApiError } from "@/services/api";
import { useAuth } from "@/hooks/useAuth";
import { useToast } from "@/hooks/useToast";
import { AnomalyDetection, Building } from "@/types";
import { formatDateTime } from "@/utils/format";
import {
  Badge,
  Button,
  Card,
  EmptyState,
  Input,
  Modal,
  PageHeader,
  Select,
  Textarea,
  severityVariant,
  statusVariant,
} from "@/components/ui";

export const AnomaliesPage: React.FC = () => {
  const { hasRole } = useAuth();
  const canRun = hasRole("super_admin", "org_admin", "facility_manager", "energy_analyst");
  const toast = useToast();

  const [items, setItems] = useState<AnomalyDetection[]>([]);
  const [buildings, setBuildings] = useState<Building[]>([]);
  const [filters, setFilters] = useState({ building: "", severity: "", status: "" });
  const [running, setRunning] = useState(false);

  const [active, setActive] = useState<AnomalyDetection | null>(null);
  const [decision, setDecision] = useState("resolved");
  const [notes, setNotes] = useState("");
  const [rootCause, setRootCause] = useState("");

  const [taskModal, setTaskModal] = useState<AnomalyDetection | null>(null);
  const [taskTitle, setTaskTitle] = useState("");

  const load = async () => {
    try {
      const params: Record<string, string> = { page_size: "60", ordering: "-anomaly_score" };
      if (filters.building) params.building = filters.building;
      if (filters.severity) params.severity = filters.severity;
      if (filters.status) params.status = filters.status;
      const [aRes, bRes] = await Promise.all([
        api.get("/anomalies/", { params }),
        api.get("/buildings/?page_size=100"),
      ]);
      setItems(aRes.data.results || []);
      setBuildings(bRes.data.results || []);
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  useEffect(() => {
    load();
  }, [filters]);

  const runDetection = async () => {
    setRunning(true);
    try {
      const payload: Record<string, unknown> = { contamination: 0.06 };
      if (filters.building) payload.building = Number(filters.building);
      const { data } = await api.post("/anomalies/run/", payload);
      toast.push(
        `Scanned ${data.analyzed_rows} readings (${data.model_version}): ${data.created_count} new anomalies & ${data.waste_findings_created} waste findings.`,
        "success"
      );
      load();
    } catch (err) {
      toast.push(extractApiError(err, "Anomaly scan failed."), "error");
    } finally {
      setRunning(false);
    }
  };

  const submitReview = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!active) return;
    try {
      await api.post(`/anomalies/${active.id}/review/`, {
        decision,
        notes,
        root_cause_notes: rootCause,
        feedback_for_retraining: decision === "false_positive",
      });
      toast.push("Anomaly review saved.", "success");
      setActive(null);
      setNotes("");
      setRootCause("");
      load();
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  const createMaintenanceTask = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!taskModal) return;
    try {
      await api.post("/maintenance/tasks/", {
        building: taskModal.building,
        equipment: taskModal.equipment,
        anomaly: taskModal.id,
        title: taskTitle,
        description: `Linked from anomaly #${taskModal.id}: ${taskModal.summary}`,
        priority: taskModal.severity === "critical" ? "critical" : "high",
      });
      toast.push("Maintenance task created from anomaly.", "success");
      setTaskModal(null);
      setTaskTitle("");
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="AI Anomaly Detection"
        subtitle="Isolation Forest flags unusual electricity readings and surfaces diagnostic contributing indicators (not causal proof) for analyst review."
        actions={
          canRun ? (
            <Button variant="lime" onClick={runDetection} disabled={running}>
              <Play className="w-4 h-4" /> {running ? "Running Isolation Forest..." : "Run Anomaly Detection"}
            </Button>
          ) : null
        }
      />

      <div className="rounded-2xl bg-sage-100 border border-sage-200 px-4 py-3 flex items-start gap-2.5 text-xs text-forest-900">
        <Info className="w-4 h-4 mt-0.5 shrink-0 text-forest-700" />
        <span>
          <strong>Methodological note:</strong> Isolation Forest identifies multivariate outliers statistically. Contributing indicators shown below provide <em>diagnostic context</em> for inspection—never proof of root cause. Mark false positives to support future model evaluation.
        </span>
      </div>

      <Card className="p-4 grid sm:grid-cols-3 gap-3">
        <Select label="Building" value={filters.building} onChange={(e) => setFilters({ ...filters, building: e.target.value })}>
          <option value="">All Buildings</option>
          {buildings.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
        </Select>
        <Select label="Severity" value={filters.severity} onChange={(e) => setFilters({ ...filters, severity: e.target.value })}>
          <option value="">All Severities</option>
          <option value="critical">Critical</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </Select>
        <Select label="Status" value={filters.status} onChange={(e) => setFilters({ ...filters, status: e.target.value })}>
          <option value="">All Statuses</option>
          <option value="open">Open</option>
          <option value="investigating">Investigating</option>
          <option value="resolved">Resolved</option>
          <option value="false_positive">False Positive</option>
        </Select>
      </Card>

      {items.length === 0 ? (
        <EmptyState
          icon={<AlertTriangle className="w-6 h-6" />}
          title="No anomalies match filters"
          description="Run Isolation Forest to scan your stored electricity readings."
        />
      ) : (
        <div className="space-y-3">
          {items.map((a) => (
            <Card key={a.id} className="p-5 hover:shadow-elevated transition-all">
              <div className="flex flex-col lg:flex-row lg:items-start justify-between gap-4">
                <div className="space-y-2 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <Badge variant={severityVariant(a.severity)} className="uppercase">{a.severity}</Badge>
                    <Badge variant={statusVariant(a.status)} className="capitalize">{a.status.replace("_", " ")}</Badge>
                    <Badge variant="dark">Score {a.anomaly_score.toFixed(2)}</Badge>
                    {a.is_synthetic && <Badge variant="warning">Synthetic</Badge>}
                    <span className="text-xs text-sage-500">{formatDateTime(a.detected_at)}</span>
                  </div>
                  <h3 className="font-display font-bold text-base text-forest-900">
                    {a.building_name} {a.zone_name ? `· ${a.zone_name}` : ""} {a.equipment_name ? `· ${a.equipment_name}` : ""}
                  </h3>
                  <p className="text-sm text-charcoal-800">{a.summary}</p>
                  <div className="flex flex-wrap gap-4 text-xs tabular-nums">
                    <span className="text-sage-600">Observed: <strong className="text-forest-900">{a.observed_kwh.toFixed(2)} kWh</strong></span>
                    <span className="text-sage-600">Baseline: <strong className="text-forest-900">{a.baseline_kwh.toFixed(2)} kWh</strong></span>
                    <span className="text-sage-600">Deviation: <strong className={a.deviation_pct >= 0 ? "text-red-600" : "text-amber-700"}>{a.deviation_pct > 0 ? "+" : ""}{a.deviation_pct.toFixed(1)}%</strong></span>
                    {a.model_version_label && <span className="text-sage-400">Model: {a.model_version_label}</span>}
                  </div>
                  {a.contributing_indicators?.length > 0 && (
                    <div className="rounded-xl bg-ivory-50 border border-sage-200/80 p-3 mt-2">
                      <p className="text-[11px] font-semibold uppercase tracking-wider text-sage-500 mb-1">Diagnostic Contributing Indicators</p>
                      <ul className="space-y-0.5 text-xs text-charcoal-700 list-disc pl-4">
                        {a.contributing_indicators.map((ind, i) => <li key={i}>{ind}</li>)}
                      </ul>
                    </div>
                  )}
                </div>

                <div className="flex lg:flex-col gap-2 shrink-0">
                  <Button variant="primary" size="sm" onClick={() => { setActive(a); setDecision("resolved"); }}>
                    <CheckCircle2 className="w-3.5 h-3.5" /> Review
                  </Button>
                  <Button
                    variant="secondary"
                    size="sm"
                    onClick={() => {
                      setTaskModal(a);
                      setTaskTitle(`Investigate ${a.equipment_name || a.building_name} anomaly`);
                    }}
                  >
                    <Wrench className="w-3.5 h-3.5" /> Create Task
                  </Button>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}

      <Modal open={Boolean(active)} title="Review Anomaly" onClose={() => setActive(null)}>
        <form onSubmit={submitReview} className="space-y-4">
          <Select label="Decision" value={decision} onChange={(e) => setDecision(e.target.value)}>
            <option value="confirmed">Confirm Anomaly (keep open)</option>
            <option value="investigating">Needs Investigation</option>
            <option value="resolved">Mark Resolved</option>
            <option value="false_positive">Mark False Positive (log feedback)</option>
          </Select>
          <Textarea label="Analyst Notes" value={notes} onChange={(e) => setNotes(e.target.value)} placeholder="Describe inspection observations..." />
          <Textarea label="Confirmed Cause (optional)" value={rootCause} onChange={(e) => setRootCause(e.target.value)} placeholder="Only record once physically verified." />
          <div className="flex justify-end gap-2">
            <Button type="button" variant="secondary" onClick={() => setActive(null)}>Cancel</Button>
            <Button type="submit" variant="lime">Submit Review</Button>
          </div>
        </form>
      </Modal>

      <Modal open={Boolean(taskModal)} title="Create Maintenance Task" onClose={() => setTaskModal(null)}>
        <form onSubmit={createMaintenanceTask} className="space-y-4">
          <Input label="Task Title" required value={taskTitle} onChange={(e) => setTaskTitle(e.target.value)} />
          <div className="flex justify-end gap-2">
            <Button type="button" variant="secondary" onClick={() => setTaskModal(null)}>Cancel</Button>
            <Button type="submit" variant="lime">Create Task</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
