import React, { useEffect, useState } from "react";
import { Plus } from "lucide-react";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, extractApiError } from "@/services/api";
import { useToast } from "@/hooks/useToast";
import { Building, EnergyReading, Equipment } from "@/types";
import { formatDateTime, formatKwh } from "@/utils/format";
import { Badge, Button, Card, Input, Modal, PageHeader, Select } from "@/components/ui";
import { CHART_COLORS } from "@/charts/theme";

export const ReadingsPage: React.FC = () => {
  const toast = useToast();
  const [readings, setReadings] = useState<EnergyReading[]>([]);
  const [buildings, setBuildings] = useState<Building[]>([]);
  const [equipment, setEquipment] = useState<Equipment[]>([]);
  const [summary, setSummary] = useState<{ total_kwh: number; avg_kwh: number; max_kwh: number; reading_count: number; series: Array<{ period: string; total_kwh: number }> } | null>(null);
  const [buildingFilter, setBuildingFilter] = useState("");
  const [granularity, setGranularity] = useState("day");
  const [modalOpen, setModalOpen] = useState(false);

  const [form, setForm] = useState({
    building: "",
    equipment: "",
    timestamp: new Date().toISOString().slice(0, 16),
    kwh: "",
    voltage: "230",
    current: "",
    power_kw: "",
    power_factor: "0.94",
    operating_state: "running",
    notes: "",
  });

  const load = async () => {
    try {
      const params: Record<string, string> = { page_size: "40", ordering: "-timestamp" };
      if (buildingFilter) params.building = buildingFilter;
      const [rRes, sRes, bRes, eRes] = await Promise.all([
        api.get("/energy/readings/", { params }),
        api.get("/energy/readings/summary/", { params: { building: buildingFilter || undefined, granularity } }),
        api.get("/buildings/?page_size=100"),
        api.get("/equipment/?page_size=100"),
      ]);
      setReadings(rRes.data.results || []);
      setSummary(sRes.data);
      setBuildings(bRes.data.results || []);
      setEquipment(eRes.data.results || []);
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  useEffect(() => {
    load();
  }, [buildingFilter, granularity]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const eq = equipment.find((x) => String(x.id) === form.equipment);
      await api.post("/energy/readings/", {
        building: Number(form.building),
        equipment: eq ? eq.id : null,
        floor: eq ? eq.floor : null,
        zone: eq ? eq.zone : null,
        timestamp: new Date(form.timestamp).toISOString(),
        kwh: Number(form.kwh),
        voltage: form.voltage ? Number(form.voltage) : null,
        current: form.current ? Number(form.current) : null,
        power_kw: form.power_kw ? Number(form.power_kw) : null,
        power_factor: form.power_factor ? Number(form.power_factor) : null,
        operating_state: form.operating_state,
        notes: form.notes,
      });
      toast.push("Electricity reading recorded.", "success");
      setModalOpen(false);
      load();
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Electricity Consumption Readings"
        subtitle="Inspect timestamped meter telemetry, aggregate by day/week/month, or log readings manually."
        actions={
          <Button variant="lime" onClick={() => { setForm({ ...form, building: String(buildings[0]?.id || "") }); setModalOpen(true); }}>
            <Plus className="w-4 h-4" /> Record Reading
          </Button>
        }
      />

      <Card className="p-4 flex flex-wrap gap-3 items-end">
        <div className="w-56">
          <Select label="Building" value={buildingFilter} onChange={(e) => setBuildingFilter(e.target.value)}>
            <option value="">All Buildings</option>
            {buildings.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
          </Select>
        </div>
        <div className="w-44">
          <Select label="Aggregation" value={granularity} onChange={(e) => setGranularity(e.target.value)}>
            <option value="day">Daily</option>
            <option value="week">Weekly</option>
            <option value="month">Monthly</option>
          </Select>
        </div>
        {summary && (
          <div className="ml-auto flex flex-wrap gap-5 text-xs">
            <div><span className="text-sage-500">Total:</span> <strong className="text-forest-900 tabular-nums">{formatKwh(summary.total_kwh)}</strong></div>
            <div><span className="text-sage-500">Average:</span> <strong className="text-forest-900 tabular-nums">{formatKwh(summary.avg_kwh)}</strong></div>
            <div><span className="text-sage-500">Peak:</span> <strong className="text-forest-900 tabular-nums">{formatKwh(summary.max_kwh)}</strong></div>
            <div><span className="text-sage-500">Count:</span> <strong className="text-forest-900 tabular-nums">{summary.reading_count.toLocaleString()}</strong></div>
          </div>
        )}
      </Card>

      {summary && summary.series.length > 0 && (
        <Card className="p-5">
          <h2 className="font-display font-bold text-base text-forest-900 mb-3">Aggregated Consumption ({granularity})</h2>
          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={summary.series}>
                <CartesianGrid strokeDasharray="3 3" stroke={CHART_COLORS.grid} />
                <XAxis dataKey="period" tick={{ fontSize: 11, fill: CHART_COLORS.sage }} tickLine={false} />
                <YAxis tick={{ fontSize: 11, fill: CHART_COLORS.sage }} tickLine={false} width={52} />
                <Tooltip formatter={(v: number) => formatKwh(v)} />
                <Area type="monotone" dataKey="total_kwh" stroke={CHART_COLORS.forest} fill={CHART_COLORS.lime} fillOpacity={0.35} strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </Card>
      )}

      <Card className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-ivory-50 text-left text-xs uppercase tracking-wider text-sage-500 border-b border-sage-200">
            <tr>
              <th className="px-4 py-3">Timestamp</th>
              <th className="px-4 py-3">Building / Equipment</th>
              <th className="px-4 py-3 text-right">kWh</th>
              <th className="px-4 py-3 text-right">Voltage / Current</th>
              <th className="px-4 py-3 text-right">PF</th>
              <th className="px-4 py-3">Source</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-sage-100">
            {readings.map((r) => (
              <tr key={r.id} className="hover:bg-ivory-50/60">
                <td className="px-4 py-2.5 text-xs tabular-nums text-charcoal-800">{formatDateTime(r.timestamp)}</td>
                <td className="px-4 py-2.5">
                  <p className="font-medium text-forest-900">{r.building_name}</p>
                  <p className="text-[11px] text-sage-500">{r.equipment_name || r.zone_name || "Whole building"}</p>
                </td>
                <td className="px-4 py-2.5 text-right font-bold tabular-nums text-forest-900">{r.kwh.toFixed(2)}</td>
                <td className="px-4 py-2.5 text-right text-xs text-sage-600 tabular-nums">
                  {r.voltage ? `${r.voltage}V` : "—"} / {r.current ? `${r.current}A` : "—"}
                </td>
                <td className="px-4 py-2.5 text-right text-xs tabular-nums">{r.power_factor ?? "—"}</td>
                <td className="px-4 py-2.5">
                  <Badge variant={r.is_synthetic ? "warning" : "default"}>
                    {r.is_synthetic ? "Synthetic" : r.source}
                  </Badge>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>

      <Modal open={modalOpen} title="Record Electricity Reading" onClose={() => setModalOpen(false)}>
        <form onSubmit={handleSubmit} className="space-y-4">
          <Select label="Building" required value={form.building} onChange={(e) => setForm({ ...form, building: e.target.value, equipment: "" })}>
            {buildings.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
          </Select>
          <Select label="Equipment (optional)" value={form.equipment} onChange={(e) => setForm({ ...form, equipment: e.target.value })}>
            <option value="">Whole Building</option>
            {equipment.filter((x) => String(x.building) === form.building).map((x) => <option key={x.id} value={x.id}>{x.name}</option>)}
          </Select>
          <div className="grid grid-cols-2 gap-3">
            <Input label="Timestamp" type="datetime-local" required value={form.timestamp} onChange={(e) => setForm({ ...form, timestamp: e.target.value })} />
            <Input label="Consumption (kWh)" type="number" step="0.01" min="0" required value={form.kwh} onChange={(e) => setForm({ ...form, kwh: e.target.value })} />
            <Input label="Voltage (V)" type="number" step="0.1" value={form.voltage} onChange={(e) => setForm({ ...form, voltage: e.target.value })} />
            <Input label="Current (A)" type="number" step="0.1" value={form.current} onChange={(e) => setForm({ ...form, current: e.target.value })} />
            <Input label="Power Factor (0-1)" type="number" step="0.01" min="0" max="1" value={form.power_factor} onChange={(e) => setForm({ ...form, power_factor: e.target.value })} />
            <Select label="Operating State" value={form.operating_state} onChange={(e) => setForm({ ...form, operating_state: e.target.value })}>
              <option value="running">Running</option>
              <option value="idle">Idle</option>
              <option value="off">Off</option>
            </Select>
          </div>
          <div className="flex justify-end gap-2">
            <Button type="button" variant="secondary" onClick={() => setModalOpen(false)}>Cancel</Button>
            <Button type="submit" variant="lime">Save Reading</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
