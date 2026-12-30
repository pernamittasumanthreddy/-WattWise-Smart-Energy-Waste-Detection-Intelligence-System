import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  AlertTriangle,
  Building2,
  DollarSign,
  Flame,
  Gauge,
  Lightbulb,
  RefreshCw,
  TrendingUp,
  Zap,
} from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api, extractApiError } from "@/services/api";
import { useToast } from "@/hooks/useToast";
import { Building, DashboardData, Equipment, Floor, Zone } from "@/types";
import { formatCurrency, formatDateTime, formatKwh } from "@/utils/format";
import {
  Badge,
  Button,
  Card,
  EmptyState,
  KpiCard,
  PageHeader,
  Select,
  SkeletonBlock,
  severityVariant,
  statusVariant,
} from "@/components/ui";
import { CHART_COLORS, PIE_PALETTE } from "@/charts/theme";

export const DashboardPage: React.FC = () => {
  const toast = useToast();
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);

  const [buildings, setBuildings] = useState<Building[]>([]);
  const [floors, setFloors] = useState<Floor[]>([]);
  const [zones, setZones] = useState<Zone[]>([]);
  const [equipment, setEquipment] = useState<Equipment[]>([]);

  const [filters, setFilters] = useState({
    building: "",
    floor: "",
    zone: "",
    equipment: "",
    start_date: "",
    end_date: "",
  });

  useEffect(() => {
    Promise.all([
      api.get("/buildings/?page_size=100"),
      api.get("/floors/?page_size=100"),
      api.get("/zones/?page_size=100"),
      api.get("/equipment/?page_size=100"),
    ])
      .then(([b, f, z, e]) => {
        setBuildings(b.data.results || []);
        setFloors(f.data.results || []);
        setZones(z.data.results || []);
        setEquipment(e.data.results || []);
      })
      .catch(() => {});
  }, []);

  const loadDashboard = async () => {
    setLoading(true);
    try {
      const params = Object.fromEntries(Object.entries(filters).filter(([, v]) => Boolean(v)));
      const { data: resp } = await api.get<DashboardData>("/analytics/dashboard/", { params });
      setData(resp);
    } catch (err) {
      toast.push(extractApiError(err, "Failed to load dashboard analytics."), "error");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboard();
  }, [filters]);

  const k = data?.kpis;
  const visibleFloors = filters.building ? floors.filter((f) => String(f.building) === filters.building) : floors;
  const visibleZones = filters.floor ? zones.filter((z) => String(z.floor) === filters.floor) : zones;
  const visibleEquip = filters.building ? equipment.filter((e) => String(e.building) === filters.building) : equipment;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Energy Performance Dashboard"
        subtitle="Live portfolio metrics aggregated directly from your stored electricity readings, ML models, and tariff configuration."
        badge={
          k?.contains_synthetic_data ? (
            <Badge variant="warning">Contains Synthetic Dev Data</Badge>
          ) : null
        }
        actions={
          <Button variant="secondary" onClick={loadDashboard}>
            <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} /> Refresh
          </Button>
        }
      />

      {/* Filter Bar */}
      <Card className="p-4">
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
          <Select
            label="Building"
            value={filters.building}
            onChange={(e) => setFilters({ ...filters, building: e.target.value, floor: "", zone: "", equipment: "" })}
          >
            <option value="">All Buildings</option>
            {buildings.map((b) => (
              <option key={b.id} value={b.id}>{b.name}</option>
            ))}
          </Select>
          <Select
            label="Floor"
            value={filters.floor}
            onChange={(e) => setFilters({ ...filters, floor: e.target.value, zone: "" })}
          >
            <option value="">All Floors</option>
            {visibleFloors.map((f) => (
              <option key={f.id} value={f.id}>{f.building_name} · {f.name}</option>
            ))}
          </Select>
          <Select
            label="Zone"
            value={filters.zone}
            onChange={(e) => setFilters({ ...filters, zone: e.target.value })}
          >
            <option value="">All Zones</option>
            {visibleZones.map((z) => (
              <option key={z.id} value={z.id}>{z.name}</option>
            ))}
          </Select>
          <Select
            label="Equipment"
            value={filters.equipment}
            onChange={(e) => setFilters({ ...filters, equipment: e.target.value })}
          >
            <option value="">All Equipment</option>
            {visibleEquip.map((eq) => (
              <option key={eq.id} value={eq.id}>{eq.name}</option>
            ))}
          </Select>
          <label className="block space-y-1.5">
            <span className="text-xs font-semibold text-charcoal-800">Start Date</span>
            <input
              type="date"
              value={filters.start_date}
              onChange={(e) => setFilters({ ...filters, start_date: e.target.value })}
              className="w-full rounded-xl border border-sage-200 bg-ivory-50/50 px-3 py-2 text-sm focus:border-forest-600 focus:bg-white focus:outline-none"
            />
          </label>
          <label className="block space-y-1.5">
            <span className="text-xs font-semibold text-charcoal-800">End Date</span>
            <input
              type="date"
              value={filters.end_date}
              onChange={(e) => setFilters({ ...filters, end_date: e.target.value })}
              className="w-full rounded-xl border border-sage-200 bg-ivory-50/50 px-3 py-2 text-sm focus:border-forest-600 focus:bg-white focus:outline-none"
            />
          </label>
        </div>
      </Card>

      {/* KPI Grid */}
      {loading && !data ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
          {Array.from({ length: 8 }).map((_, i) => (
            <SkeletonBlock key={i} className="h-36" />
          ))}
        </div>
      ) : k ? (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
            <KpiCard
              accent
              label="Total Energy Consumption"
              value={formatKwh(k.total_kwh)}
              subtext={`${k.reading_count.toLocaleString()} readings across ${k.building_count} building(s)`}
              icon={<Zap className="w-5 h-5" />}
            />
            <KpiCard
              label="Estimated Electricity Bill"
              value={formatCurrency(k.estimated_bill, k.currency)}
              subtext={`Current period: ${formatKwh(k.current_month_kwh)} · Rate ${k.currency} ${k.tariff_rate}/kWh`}
              icon={<DollarSign className="w-5 h-5" />}
            />
            <KpiCard
              label="Open Anomalies"
              value={String(k.anomalies_open)}
              subtext={`${k.anomalies_total} total flagged · ${k.anomalies_critical} high/critical open`}
              icon={<AlertTriangle className="w-5 h-5" />}
              badge={k.anomalies_critical > 0 ? <Badge variant="danger">{k.anomalies_critical} critical</Badge> : undefined}
            />
            <KpiCard
              label="Energy Efficiency Score"
              value={`${k.efficiency_score.toFixed(1)} / 100`}
              subtext={`Target: ${formatKwh(k.monthly_target_kwh)}/mo`}
              icon={<Gauge className="w-5 h-5" />}
            />
            <KpiCard
              label="Potential Energy Wastage"
              value={formatKwh(k.potential_waste_kwh)}
              subtext={`${k.confirmed_waste_count} confirmed · ${k.possible_waste_count} requiring inspection`}
              icon={<Flame className="w-5 h-5" />}
            />
            <KpiCard
              label="Predicted Next-Day Load"
              value={formatKwh(k.predicted_next_day_kwh)}
              subtext={`Next-week forecast: ${formatKwh(k.predicted_next_week_kwh)}`}
              icon={<TrendingUp className="w-5 h-5" />}
            />
            <KpiCard
              label="Saving Opportunities"
              value={formatCurrency(k.potential_savings_cost, k.currency)}
              subtext={`Est. ${formatKwh(k.potential_savings_kwh)} recoverable`}
              icon={<Lightbulb className="w-5 h-5" />}
            />
            <KpiCard
              label="Assets & Maintenance"
              value={`${k.equipment_count} assets`}
              subtext={`${k.pending_maintenance_tasks} active maintenance task(s)`}
              icon={<Building2 className="w-5 h-5" />}
            />
          </div>

          {/* Trend + Building Comparison */}
          <div className="grid lg:grid-cols-12 gap-5">
            <Card className="lg:col-span-8 p-5">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h2 className="font-display font-bold text-lg text-forest-900">Consumption Trend</h2>
                  <p className="text-xs text-sage-500">Daily aggregated kWh consumption from stored readings</p>
                </div>
                <Link to="/readings" className="text-xs font-semibold text-forest-700 hover:underline">
                  View readings →
                </Link>
              </div>
              {data.trend.length === 0 ? (
                <EmptyState title="No readings yet" description="Import a CSV/Excel dataset or log readings manually to visualize trends." />
              ) : (
                <div className="h-72 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={data.trend}>
                      <defs>
                        <linearGradient id="trendGrad" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="5%" stopColor={CHART_COLORS.forest} stopOpacity={0.35} />
                          <stop offset="95%" stopColor={CHART_COLORS.lime} stopOpacity={0.05} />
                        </linearGradient>
                      </defs>
                      <CartesianGrid strokeDasharray="3 3" stroke={CHART_COLORS.grid} />
                      <XAxis dataKey="date" tick={{ fontSize: 11, fill: CHART_COLORS.sage }} tickLine={false} />
                      <YAxis tick={{ fontSize: 11, fill: CHART_COLORS.sage }} tickLine={false} width={50} />
                      <Tooltip
                        contentStyle={{ borderRadius: 12, border: `1px solid ${CHART_COLORS.grid}`, fontSize: 12 }}
                      />
                      <Area
                        type="monotone"
                        dataKey="kwh"
                        name="Consumption (kWh)"
                        stroke={CHART_COLORS.forest}
                        strokeWidth={2.5}
                        fill="url(#trendGrad)"
                      />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
              )}
            </Card>

            <Card className="lg:col-span-4 p-5">
              <div className="mb-4">
                <h2 className="font-display font-bold text-lg text-forest-900">Equipment Category Mix</h2>
                <p className="text-xs text-sage-500">Share of recorded kWh by appliance category</p>
              </div>
              {data.category_breakdown.length === 0 ? (
                <EmptyState title="No equipment data" description="Assign readings to equipment to see category breakdown." />
              ) : (
                <>
                  <div className="h-52 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie
                          data={data.category_breakdown}
                          dataKey="kwh"
                          nameKey="category"
                          innerRadius={48}
                          outerRadius={80}
                          paddingAngle={2}
                        >
                          {data.category_breakdown.map((_, idx) => (
                            <Cell key={idx} fill={PIE_PALETTE[idx % PIE_PALETTE.length]} />
                          ))}
                        </Pie>
                        <Tooltip formatter={(v: number) => formatKwh(v)} />
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                  <div className="mt-2 space-y-1.5">
                    {data.category_breakdown.slice(0, 5).map((item, idx) => (
                      <div key={item.category} className="flex items-center justify-between text-xs">
                        <span className="flex items-center gap-2 text-charcoal-800">
                          <span className="h-2.5 w-2.5 rounded-full" style={{ background: PIE_PALETTE[idx % PIE_PALETTE.length] }} />
                          {item.category}
                        </span>
                        <span className="font-semibold tabular-nums text-forest-900">{formatKwh(item.kwh)}</span>
                      </div>
                    ))}
                  </div>
                </>
              )}
            </Card>
          </div>

          {/* Building Comparison & Top Zones */}
          <div className="grid lg:grid-cols-12 gap-5">
            <Card className="lg:col-span-7 p-5">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h2 className="font-display font-bold text-lg text-forest-900">Building Comparison</h2>
                  <p className="text-xs text-sage-500">Total recorded consumption (kWh) vs monthly target</p>
                </div>
                <Link to="/buildings" className="text-xs font-semibold text-forest-700 hover:underline">Manage →</Link>
              </div>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.building_comparison}>
                    <CartesianGrid strokeDasharray="3 3" stroke={CHART_COLORS.grid} />
                    <XAxis dataKey="name" tick={{ fontSize: 11, fill: CHART_COLORS.sage }} tickLine={false} />
                    <YAxis tick={{ fontSize: 11, fill: CHART_COLORS.sage }} tickLine={false} width={52} />
                    <Tooltip />
                    <Bar dataKey="total_kwh" name="Recorded kWh" fill={CHART_COLORS.forest} radius={[8, 8, 0, 0]} />
                    <Bar dataKey="monthly_target_kwh" name="Target kWh" fill={CHART_COLORS.lime} radius={[8, 8, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </Card>

            <Card className="lg:col-span-5 p-5">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h2 className="font-display font-bold text-lg text-forest-900">Recent Anomalies</h2>
                  <p className="text-xs text-sage-500">Latest Isolation Forest flags</p>
                </div>
                <Link to="/anomalies" className="text-xs font-semibold text-forest-700 hover:underline">Review all →</Link>
              </div>
              <div className="space-y-2.5 max-h-64 overflow-y-auto pr-1">
                {data.recent_anomalies.length === 0 ? (
                  <p className="text-sm text-sage-500 py-8 text-center">No anomalies flagged for this filter.</p>
                ) : (
                  data.recent_anomalies.map((a) => (
                    <div key={a.id} className="rounded-xl border border-sage-200/80 bg-ivory-50/70 p-3">
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-xs font-semibold text-forest-900 truncate">
                          {a.building__name} {a.equipment__name ? `· ${a.equipment__name}` : ""}
                        </span>
                        <div className="flex gap-1.5">
                          <Badge variant={severityVariant(a.severity)}>{a.severity}</Badge>
                          <Badge variant={statusVariant(a.status)}>{a.status}</Badge>
                        </div>
                      </div>
                      <p className="mt-1 text-xs text-sage-600">{a.summary}</p>
                      <p className="mt-1 text-[10px] text-sage-400">{formatDateTime(a.detected_at)}</p>
                    </div>
                  ))
                )}
              </div>
            </Card>
          </div>
        </>
      ) : null}
    </div>
  );
};
