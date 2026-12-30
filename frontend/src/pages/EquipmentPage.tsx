import React, { useEffect, useState } from "react";
import { Cpu, Plus } from "lucide-react";
import { api, extractApiError } from "@/services/api";
import { useAuth } from "@/hooks/useAuth";
import { useToast } from "@/hooks/useToast";
import { Building, Equipment, Zone } from "@/types";
import { formatKwh } from "@/utils/format";
import {
  Badge,
  Button,
  Card,
  EmptyState,
  Input,
  Modal,
  PageHeader,
  Select,
  statusVariant,
} from "@/components/ui";

const CATEGORIES = [
  ["air_conditioner", "Air Conditioner"],
  ["fan", "Fan"],
  ["lighting", "Lighting System"],
  ["computer", "Computer"],
  ["refrigerator", "Refrigerator"],
  ["pump", "Pump"],
  ["industrial_motor", "Industrial Motor"],
  ["elevator", "Elevator"],
  ["other", "Other Electrical Appliance"],
];

export const EquipmentPage: React.FC = () => {
  const { hasRole } = useAuth();
  const canWrite = hasRole("super_admin", "org_admin", "facility_manager");
  const toast = useToast();

  const [equipment, setEquipment] = useState<Equipment[]>([]);
  const [buildings, setBuildings] = useState<Building[]>([]);
  const [zones, setZones] = useState<Zone[]>([]);
  const [categoryFilter, setCategoryFilter] = useState("");
  const [modalOpen, setModalOpen] = useState(false);

  const [form, setForm] = useState({
    building: "",
    zone: "",
    name: "",
    asset_tag: "",
    category: "air_conditioner",
    rated_power_kw: "5.0",
    expected_daily_hours: "10",
    status: "active",
  });

  const load = async () => {
    try {
      const params: Record<string, string> = { page_size: "100" };
      if (categoryFilter) params.category = categoryFilter;
      const [eqRes, bRes, zRes] = await Promise.all([
        api.get("/equipment/", { params }),
        api.get("/buildings/?page_size=100"),
        api.get("/zones/?page_size=100"),
      ]);
      setEquipment(eqRes.data.results || []);
      setBuildings(bRes.data.results || []);
      setZones(zRes.data.results || []);
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  useEffect(() => {
    load();
  }, [categoryFilter]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const z = zones.find((item) => String(item.id) === form.zone);
      await api.post("/equipment/", {
        ...form,
        building: Number(form.building),
        zone: form.zone ? Number(form.zone) : null,
        floor: z ? z.floor : null,
        rated_power_kw: Number(form.rated_power_kw),
        expected_daily_hours: Number(form.expected_daily_hours),
      });
      toast.push("Equipment registered.", "success");
      setModalOpen(false);
      load();
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Smart Equipment Monitoring"
        subtitle="Track rated power, expected vs actual consumption, open anomalies, and calculated efficiency score for every electrical asset."
        actions={
          canWrite ? (
            <Button
              variant="lime"
              onClick={() => {
                setForm({ ...form, building: String(buildings[0]?.id || "") });
                setModalOpen(true);
              }}
            >
              <Plus className="w-4 h-4" /> Register Equipment
            </Button>
          ) : null
        }
      />

      <Card className="p-4 max-w-xs">
        <Select label="Category" value={categoryFilter} onChange={(e) => setCategoryFilter(e.target.value)}>
          <option value="">All Categories</option>
          {CATEGORIES.map(([val, label]) => <option key={val} value={val}>{label}</option>)}
        </Select>
      </Card>

      {equipment.length === 0 ? (
        <EmptyState icon={<Cpu className="w-6 h-6" />} title="No equipment registered" description="Register HVAC units, lighting, pumps, motors, or appliances to monitor efficiency." />
      ) : (
        <Card className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-ivory-50 text-left text-xs uppercase tracking-wider text-sage-500 border-b border-sage-200">
              <tr>
                <th className="px-4 py-3">Asset</th>
                <th className="px-4 py-3">Category</th>
                <th className="px-4 py-3">Location</th>
                <th className="px-4 py-3 text-right">Rated kW</th>
                <th className="px-4 py-3 text-right">Expected / Actual</th>
                <th className="px-4 py-3 text-right">Efficiency</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-sage-100">
              {equipment.map((eq) => (
                <tr key={eq.id} className="hover:bg-ivory-50/60">
                  <td className="px-4 py-3">
                    <p className="font-semibold text-forest-900">{eq.name}</p>
                    <p className="text-[11px] text-sage-500">{eq.asset_tag || "—"} {eq.anomaly_count > 0 ? `· ${eq.anomaly_count} open alerts` : ""}</p>
                  </td>
                  <td className="px-4 py-3"><Badge variant="muted">{eq.category_label}</Badge></td>
                  <td className="px-4 py-3 text-xs text-sage-600">
                    {eq.building_name} {eq.zone_name ? `· ${eq.zone_name}` : ""}
                  </td>
                  <td className="px-4 py-3 text-right tabular-nums">{Number(eq.rated_power_kw).toFixed(1)} kW</td>
                  <td className="px-4 py-3 text-right text-xs tabular-nums">
                    <span className="text-sage-500">{formatKwh(eq.expected_monthly_kwh)}</span>
                    <span className="mx-1">/</span>
                    <span className="font-semibold text-forest-900">{formatKwh(eq.actual_kwh)}</span>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <span className={`font-bold tabular-nums ${eq.efficiency_score >= 80 ? "text-emerald-700" : eq.efficiency_score >= 60 ? "text-amber-700" : "text-red-600"}`}>
                      {eq.efficiency_score.toFixed(0)}
                    </span>
                  </td>
                  <td className="px-4 py-3"><Badge variant={statusVariant(eq.status)} className="capitalize">{eq.status}</Badge></td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}

      <Modal open={modalOpen} title="Register Equipment" onClose={() => setModalOpen(false)}>
        <form onSubmit={handleCreate} className="space-y-4">
          <Input label="Equipment Name" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <Select label="Building" required value={form.building} onChange={(e) => setForm({ ...form, building: e.target.value, zone: "" })}>
              {buildings.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
            </Select>
            <Select label="Zone (optional)" value={form.zone} onChange={(e) => setForm({ ...form, zone: e.target.value })}>
              <option value="">None</option>
              {zones.filter((z) => String(z.building_id) === form.building).map((z) => <option key={z.id} value={z.id}>{z.name}</option>)}
            </Select>
            <Select label="Category" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}>
              {CATEGORIES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
            </Select>
            <Input label="Asset Tag" value={form.asset_tag} onChange={(e) => setForm({ ...form, asset_tag: e.target.value })} />
            <Input label="Rated Power (kW)" type="number" step="0.1" required value={form.rated_power_kw} onChange={(e) => setForm({ ...form, rated_power_kw: e.target.value })} />
            <Input label="Expected Daily Hours" type="number" step="0.5" required value={form.expected_daily_hours} onChange={(e) => setForm({ ...form, expected_daily_hours: e.target.value })} />
          </div>
          <div className="flex justify-end gap-2">
            <Button type="button" variant="secondary" onClick={() => setModalOpen(false)}>Cancel</Button>
            <Button type="submit" variant="lime">Register Asset</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
