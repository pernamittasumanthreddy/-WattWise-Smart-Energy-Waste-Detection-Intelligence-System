import React, { useEffect, useState } from "react";
import { Play, TrendingUp } from "lucide-react";
import {
  Area,
  Bar,
  BarChart,
  CartesianGrid,
  ComposedChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api, extractApiError } from "@/services/api";
import { useAuth } from "@/hooks/useAuth";
import { useToast } from "@/hooks/useToast";
import { Building, MLModelVersion, Prediction } from "@/types";
import { formatDate, formatDateTime, formatKwh } from "@/utils/format";
import { Badge, Button, Card, EmptyState, PageHeader, Select } from "@/components/ui";
import { CHART_COLORS } from "@/charts/theme";

export const PredictionsPage: React.FC = () => {
  const { hasRole } = useAuth();
  const canTrain = hasRole("super_admin", "org_admin", "facility_manager", "energy_analyst");
  const toast = useToast();

  const [buildings, setBuildings] = useState<Building[]>([]);
  const [building, setBuilding] = useState("");
  const [horizon, setHorizon] = useState<"evaluation" | "next_day" | "next_week" | "next_month">("evaluation");
  const [preds, setPreds] = useState<Prediction[]>([]);
  const [models, setModels] = useState<MLModelVersion[]>([]);
  const [training, setTraining] = useState(false);

  const load = async () => {
    try {
      const [bRes, mRes] = await Promise.all([
        api.get("/buildings/?page_size=100"),
        api.get("/predictions/comparison/"),
      ]);
      const bs = bRes.data.results || [];
      setBuildings(bs);
      setModels(mRes.data.models || []);
      const bId = building || (bs[0]?.id ? String(bs[0].id) : "");
      if (bId && !building) setBuilding(bId);
      const pRes = await api.get("/predictions/", {
        params: { building: bId || undefined, horizon, page_size: "100" },
      });
      setPreds(pRes.data.results || []);
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  useEffect(() => {
    load();
  }, [building, horizon]);

  const handleTrain = async () => {
    setTraining(true);
    try {
      const payload = building ? { building: Number(building) } : {};
      const { data } = await api.post("/predictions/train/", payload);
      toast.push(
        `Trained models on ${data.buildings_processed} building(s). Best: ${data.best_model_type || "baseline"} (${data.predictions_created} forecasts saved).`,
        "success"
      );
      load();
    } catch (err) {
      toast.push(extractApiError(err, "Training failed."), "error");
    } finally {
      setTraining(false);
    }
  };

  const chartData = preds.map((p) => ({
    label: horizon === "next_day" || horizon === "evaluation" ? formatDateTime(p.target_timestamp) : formatDate(p.target_timestamp),
    predicted: p.predicted_kwh,
    actual: p.actual_kwh,
    upper: p.upper_bound_kwh,
    lower: p.lower_bound_kwh,
  }));

  return (
    <div className="space-y-6">
      <PageHeader
        title="Energy Consumption Predictions"
        subtitle="Strict time-based train/test splits comparing Linear Regression, Random Forest, and Gradient Boosting across next-day, next-week, and next-month horizons."
        actions={
          canTrain ? (
            <Button variant="lime" onClick={handleTrain} disabled={training}>
              <Play className="w-4 h-4" /> {training ? "Training Models..." : "Retrain & Forecast"}
            </Button>
          ) : null
        }
      />

      <Card className="p-4 flex flex-wrap gap-3">
        <div className="w-60">
          <Select label="Building" value={building} onChange={(e) => setBuilding(e.target.value)}>
            {buildings.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
          </Select>
        </div>
        <div className="w-56">
          <Select label="Horizon / View" value={horizon} onChange={(e) => setHorizon(e.target.value as typeof horizon)}>
            <option value="evaluation">Actual vs Predicted (Test Split)</option>
            <option value="next_day">Next Day (Hourly)</option>
            <option value="next_week">Next Week (Daily)</option>
            <option value="next_month">Next Month (Weekly)</option>
          </Select>
        </div>
      </Card>

      <Card className="p-5">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h2 className="font-display font-bold text-lg text-forest-900">
              {horizon === "evaluation" ? "Actual vs Predicted Consumption (Held-out Test Split)" : `Forecast — ${horizon.replace("_", " ").toUpperCase()}`}
            </h2>
            <p className="text-xs text-sage-500">Zero data leakage: past-only lag & calendar features</p>
          </div>
          {preds[0]?.model_type && <Badge variant="dark">{preds[0].model_type.replace("_", " ")} · {preds[0].model_version_label}</Badge>}
        </div>
        {chartData.length === 0 ? (
          <EmptyState icon={<TrendingUp className="w-6 h-6" />} title="No forecasts available" description="Click Retrain & Forecast to train regression models on recorded readings." />
        ) : horizon === "next_week" || horizon === "next_month" ? (
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke={CHART_COLORS.grid} />
                <XAxis dataKey="label" tick={{ fontSize: 11, fill: CHART_COLORS.sage }} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: CHART_COLORS.sage }} tickLine={false} width={58} />
                <Tooltip formatter={(v: number) => formatKwh(v)} />
                <Bar dataKey="predicted" name="Predicted kWh" fill={CHART_COLORS.forest} radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        ) : (
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <ComposedChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke={CHART_COLORS.grid} />
                <XAxis dataKey="label" tick={{ fontSize: 10, fill: CHART_COLORS.sage }} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: CHART_COLORS.sage }} tickLine={false} width={52} />
                <Tooltip formatter={(v: number) => formatKwh(v)} />
                <Area type="monotone" dataKey="upper" stroke="none" fill={CHART_COLORS.lime} fillOpacity={0.18} name="Upper Band" />
                {horizon === "evaluation" && (
                  <Line type="monotone" dataKey="actual" name="Actual kWh" stroke={CHART_COLORS.charcoal} strokeWidth={2} dot={false} />
                )}
                <Line type="monotone" dataKey="predicted" name="Predicted kWh" stroke={CHART_COLORS.limeDeep} strokeWidth={2.5} strokeDasharray={horizon === "evaluation" ? "4 3" : undefined} dot={false} />
              </ComposedChart>
            </ResponsiveContainer>
          </div>
        )}
      </Card>

      {/* Model Comparison Registry */}
      <Card className="overflow-x-auto">
        <div className="px-5 py-4 border-b border-sage-200">
          <h2 className="font-display font-bold text-base text-forest-900">Model Registry & Evaluation Comparison</h2>
        </div>
        <table className="w-full text-sm">
          <thead className="bg-ivory-50 text-left text-xs uppercase tracking-wider text-sage-500 border-b border-sage-200">
            <tr>
              <th className="px-4 py-3">Model</th>
              <th className="px-4 py-3">Version</th>
              <th className="px-4 py-3 text-right">MAE</th>
              <th className="px-4 py-3 text-right">RMSE</th>
              <th className="px-4 py-3 text-right">R²</th>
              <th className="px-4 py-3 text-right">Train / Test</th>
              <th className="px-4 py-3">Active</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-sage-100">
            {models.map((m) => (
              <tr key={m.id} className="hover:bg-ivory-50/60">
                <td className="px-4 py-3 font-medium text-forest-900">{m.name}</td>
                <td className="px-4 py-3 text-xs text-sage-500 font-mono">{m.version}</td>
                <td className="px-4 py-3 text-right tabular-nums">{String(m.metrics?.mae ?? "—")}</td>
                <td className="px-4 py-3 text-right tabular-nums font-semibold">{String(m.metrics?.rmse ?? "—")}</td>
                <td className="px-4 py-3 text-right tabular-nums">{String(m.metrics?.r2 ?? "—")}</td>
                <td className="px-4 py-3 text-right text-xs tabular-nums text-sage-600">{m.training_rows} / {m.test_rows}</td>
                <td className="px-4 py-3">{m.is_active ? <Badge variant="lime">Best</Badge> : <Badge variant="muted">Archived</Badge>}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
    </div>
  );
};
