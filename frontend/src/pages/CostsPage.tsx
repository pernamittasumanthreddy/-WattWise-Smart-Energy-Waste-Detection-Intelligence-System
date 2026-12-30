import React, { useEffect, useState } from "react";
import { DollarSign, Plus } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, extractApiError } from "@/services/api";
import { useAuth } from "@/hooks/useAuth";
import { useToast } from "@/hooks/useToast";
import { Building, EnergyTariff, Organization, UtilityBill } from "@/types";
import { formatCurrency, formatDate } from "@/utils/format";
import { Badge, Button, Card, Input, KpiCard, Modal, PageHeader, Select } from "@/components/ui";
import { CHART_COLORS } from "@/charts/theme";

interface CostAnalytics {
  currency: string;
  active_tariff: string;
  base_rate: number;
  monthly_costs: Array<{ month: string; kwh: number; estimated_cost: number }>;
  building_costs: Array<{ building_id: number; building_name: string; kwh: number; estimated_cost: number; target_cost: number; overrun: number }>;
  savings_achieved: number;
  savings_potential: number;
}

export const CostsPage: React.FC = () => {
  const { hasRole } = useAuth();
  const canEditTariff = hasRole("super_admin", "org_admin");
  const toast = useToast();

  const [analytics, setAnalytics] = useState<CostAnalytics | null>(null);
  const [tariffs, setTariffs] = useState<EnergyTariff[]>([]);
  const [bills, setBills] = useState<UtilityBill[]>([]);
  const [buildings, setBuildings] = useState<Building[]>([]);
  const [orgs, setOrgs] = useState<Organization[]>([]);
  const [modal, setModal] = useState<"tariff" | "bill" | null>(null);

  const [tariffForm, setTariffForm] = useState({ name: "", currency: "USD", base_rate_per_kwh: "0.15", fixed_monthly_charge: "100", is_default: false, organization: "" });
  const [billForm, setBillForm] = useState({ building: "", billing_period_start: "", billing_period_end: "", recorded_kwh: "", recorded_amount: "" });

  const load = async () => {
    try {
      const [aRes, tRes, bRes, bldRes, oRes] = await Promise.all([
        api.get<CostAnalytics>("/analytics/cost/"),
        api.get("/tariffs/?page_size=50"),
        api.get("/tariffs/bills/?page_size=50"),
        api.get("/buildings/?page_size=100"),
        api.get("/organizations/?page_size=50"),
      ]);
      setAnalytics(aRes.data);
      setTariffs(tRes.data.results || []);
      setBills(bRes.data.results || []);
      setBuildings(bldRes.data.results || []);
      setOrgs(oRes.data.results || []);
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  useEffect(() => {
    load();
  }, []);

  const saveTariff = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/tariffs/", {
        ...tariffForm,
        base_rate_per_kwh: Number(tariffForm.base_rate_per_kwh),
        fixed_monthly_charge: Number(tariffForm.fixed_monthly_charge),
        organization: tariffForm.organization ? Number(tariffForm.organization) : orgs[0]?.id,
      });
      toast.push("Tariff schedule created.", "success");
      setModal(null);
      load();
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  const saveBill = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/tariffs/bills/", {
        building: Number(billForm.building),
        billing_period_start: billForm.billing_period_start,
        billing_period_end: billForm.billing_period_end,
        recorded_kwh: Number(billForm.recorded_kwh),
        recorded_amount: Number(billForm.recorded_amount),
      });
      toast.push("Utility bill recorded & compared against tariff estimate.", "success");
      setModal(null);
      load();
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  const curr = analytics?.currency || "USD";

  return (
    <div className="space-y-6">
      <PageHeader
        title="Electricity Cost Analytics"
        subtitle="Configure flat or tiered tariff slabs, compare estimated vs recorded utility bills, track cost overruns, and monitor savings."
        actions={
          <>
            <Button variant="secondary" onClick={() => { setBillForm({ ...billForm, building: String(buildings[0]?.id || "") }); setModal("bill"); }}>
              <Plus className="w-4 h-4" /> Record Bill
            </Button>
            {canEditTariff && (
              <Button variant="lime" onClick={() => { setTariffForm({ ...tariffForm, organization: String(orgs[0]?.id || "") }); setModal("tariff"); }}>
                <Plus className="w-4 h-4" /> New Tariff
              </Button>
            )}
          </>
        }
      />

      {analytics && (
        <>
          <div className="grid sm:grid-cols-3 gap-4">
            <KpiCard accent label="Active Tariff" value={`${curr} ${analytics.base_rate}/kWh`} subtext={analytics.active_tariff} icon={<DollarSign className="w-5 h-5" />} />
            <KpiCard label="Estimated Savings Potential" value={formatCurrency(analytics.savings_potential, curr)} subtext="Open/accepted recommendations" icon={<DollarSign className="w-5 h-5" />} />
            <KpiCard label="Savings Achieved" value={formatCurrency(analytics.savings_achieved, curr)} subtext="Implemented recommendations" icon={<DollarSign className="w-5 h-5" />} />
          </div>

          <Card className="p-5">
            <h2 className="font-display font-bold text-lg text-forest-900 mb-4">Building Cost vs Target Budget</h2>
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={analytics.building_costs}>
                  <CartesianGrid strokeDasharray="3 3" stroke={CHART_COLORS.grid} />
                  <XAxis dataKey="building_name" tick={{ fontSize: 11, fill: CHART_COLORS.sage }} tickLine={false} />
                  <YAxis tick={{ fontSize: 11, fill: CHART_COLORS.sage }} tickLine={false} width={58} />
                  <Tooltip formatter={(v: number) => formatCurrency(v, curr)} />
                  <Bar dataKey="estimated_cost" name="Estimated Cost" fill={CHART_COLORS.forest} radius={[8, 8, 0, 0]} />
                  <Bar dataKey="target_cost" name="Target Cost" fill={CHART_COLORS.lime} radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </Card>
        </>
      )}

      <div className="grid lg:grid-cols-2 gap-5">
        <Card className="p-5 overflow-x-auto">
          <h3 className="font-display font-bold text-base text-forest-900 mb-3">Configured Tariff Schedules</h3>
          <div className="space-y-2.5">
            {tariffs.map((t) => (
              <div key={t.id} className="rounded-xl border border-sage-200 bg-ivory-50 p-3.5">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold text-sm text-forest-900">{t.name}</span>
                  {t.is_default && <Badge variant="lime">Default</Badge>}
                </div>
                <p className="text-xs text-sage-600 mt-1 tabular-nums">
                  Base: {t.currency} {t.base_rate_per_kwh}/kWh · Fixed: {t.currency} {t.fixed_monthly_charge}/mo
                </p>
                {t.slabs?.length > 0 && (
                  <p className="text-[11px] text-forest-700 mt-1">
                    Tiered slabs: {t.slabs.map((s) => `${s.up_to_kwh ? `≤${s.up_to_kwh}` : "∞"} kWh @ ${s.rate}`).join(" · ")}
                  </p>
                )}
              </div>
            ))}
          </div>
        </Card>

        <Card className="p-5 overflow-x-auto">
          <h3 className="font-display font-bold text-base text-forest-900 mb-3">Recorded vs Estimated Utility Bills</h3>
          <table className="w-full text-xs">
            <thead className="text-left text-sage-500 border-b border-sage-200">
              <tr>
                <th className="py-2 pr-2">Building / Period</th>
                <th className="py-2 pr-2 text-right">Estimated</th>
                <th className="py-2 pr-2 text-right">Recorded</th>
                <th className="py-2 text-right">Variance</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-sage-100">
              {bills.map((b) => (
                <tr key={b.id}>
                  <td className="py-2.5 pr-2">
                    <p className="font-semibold text-forest-900">{b.building_name}</p>
                    <p className="text-[10px] text-sage-500">{formatDate(b.billing_period_start)} – {formatDate(b.billing_period_end)}</p>
                  </td>
                  <td className="py-2.5 pr-2 text-right tabular-nums">{formatCurrency(b.estimated_amount, curr)}</td>
                  <td className="py-2.5 pr-2 text-right font-semibold tabular-nums">{formatCurrency(b.recorded_amount, curr)}</td>
                  <td className={`py-2.5 text-right font-bold tabular-nums ${b.variance_amount > 0 ? "text-red-600" : "text-emerald-700"}`}>
                    {b.variance_amount > 0 ? "+" : ""}{formatCurrency(b.variance_amount, curr)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      </div>

      <Modal open={modal === "tariff"} title="Create Tariff Schedule" onClose={() => setModal(null)}>
        <form onSubmit={saveTariff} className="space-y-4">
          <Input label="Tariff Name" required value={tariffForm.name} onChange={(e) => setTariffForm({ ...tariffForm, name: e.target.value })} />
          <div className="grid grid-cols-3 gap-3">
            <Input label="Currency" required value={tariffForm.currency} onChange={(e) => setTariffForm({ ...tariffForm, currency: e.target.value })} />
            <Input label="Base Rate / kWh" type="number" step="0.0001" required value={tariffForm.base_rate_per_kwh} onChange={(e) => setTariffForm({ ...tariffForm, base_rate_per_kwh: e.target.value })} />
            <Input label="Fixed / Month" type="number" step="0.01" required value={tariffForm.fixed_monthly_charge} onChange={(e) => setTariffForm({ ...tariffForm, fixed_monthly_charge: e.target.value })} />
          </div>
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" checked={tariffForm.is_default} onChange={(e) => setTariffForm({ ...tariffForm, is_default: e.target.checked })} />
            Set as organization default
          </label>
          <div className="flex justify-end gap-2">
            <Button type="button" variant="secondary" onClick={() => setModal(null)}>Cancel</Button>
            <Button type="submit" variant="lime">Create Tariff</Button>
          </div>
        </form>
      </Modal>

      <Modal open={modal === "bill"} title="Record Utility Bill" onClose={() => setModal(null)}>
        <form onSubmit={saveBill} className="space-y-4">
          <Select label="Building" required value={billForm.building} onChange={(e) => setBillForm({ ...billForm, building: e.target.value })}>
            {buildings.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
          </Select>
          <div className="grid grid-cols-2 gap-3">
            <Input label="Period Start" type="date" required value={billForm.billing_period_start} onChange={(e) => setBillForm({ ...billForm, billing_period_start: e.target.value })} />
            <Input label="Period End" type="date" required value={billForm.billing_period_end} onChange={(e) => setBillForm({ ...billForm, billing_period_end: e.target.value })} />
            <Input label="Billed kWh" type="number" step="0.01" required value={billForm.recorded_kwh} onChange={(e) => setBillForm({ ...billForm, recorded_kwh: e.target.value })} />
            <Input label="Billed Amount" type="number" step="0.01" required value={billForm.recorded_amount} onChange={(e) => setBillForm({ ...billForm, recorded_amount: e.target.value })} />
          </div>
          <div className="flex justify-end gap-2">
            <Button type="button" variant="secondary" onClick={() => setModal(null)}>Cancel</Button>
            <Button type="submit" variant="lime">Save Bill</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
