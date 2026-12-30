import React, { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { Building2, Edit2, Plus, Trash2 } from "lucide-react";
import { api, extractApiError } from "@/services/api";
import { useAuth } from "@/hooks/useAuth";
import { useToast } from "@/hooks/useToast";
import { Building, EnergyTariff, Organization } from "@/types";
import { formatKwh } from "@/utils/format";
import {
  Badge,
  Button,
  Card,
  ConfirmDialog,
  EmptyState,
  Input,
  Modal,
  PageHeader,
  Select,
  SkeletonBlock,
  Textarea,
} from "@/components/ui";

const EMPTY_FORM = {
  name: "",
  code: "",
  address: "",
  city: "",
  building_type: "office",
  category: "Standard",
  area_sqm: "1200",
  num_floors: "3",
  operating_start_hour: "8",
  operating_end_hour: "19",
  operates_weekends: false,
  monthly_target_kwh: "12000",
  tariff: "",
  organization: "",
  notes: "",
};

export const BuildingsPage: React.FC = () => {
  const { hasRole } = useAuth();
  const canWrite = hasRole("super_admin", "org_admin", "facility_manager");
  const toast = useToast();
  const [searchParams] = useSearchParams();

  const [buildings, setBuildings] = useState<Building[]>([]);
  const [tariffs, setTariffs] = useState<EnergyTariff[]>([]);
  const [orgs, setOrgs] = useState<Organization[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState(searchParams.get("search") || "");
  const [typeFilter, setTypeFilter] = useState("");

  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState<Building | null>(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [saving, setSaving] = useState(false);
  const [toDelete, setToDelete] = useState<Building | null>(null);

  const load = async () => {
    setLoading(true);
    try {
      const params: Record<string, string> = { page_size: "100" };
      if (search) params.search = search;
      if (typeFilter) params.building_type = typeFilter;
      const [bRes, tRes, oRes] = await Promise.all([
        api.get("/buildings/", { params }),
        api.get("/tariffs/?page_size=100"),
        api.get("/organizations/?page_size=100"),
      ]);
      setBuildings(bRes.data.results || []);
      setTariffs(tRes.data.results || []);
      setOrgs(oRes.data.results || []);
    } catch (err) {
      toast.push(extractApiError(err, "Could not load buildings."), "error");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, [typeFilter]);

  const openCreate = () => {
    setEditing(null);
    setForm({ ...EMPTY_FORM, organization: orgs[0]?.id ? String(orgs[0].id) : "", tariff: tariffs[0]?.id ? String(tariffs[0].id) : "" });
    setModalOpen(true);
  };

  const openEdit = (b: Building) => {
    setEditing(b);
    setForm({
      name: b.name,
      code: b.code,
      address: b.address,
      city: b.city,
      building_type: b.building_type,
      category: b.category,
      area_sqm: String(b.area_sqm),
      num_floors: String(b.num_floors),
      operating_start_hour: String(b.operating_start_hour),
      operating_end_hour: String(b.operating_end_hour),
      operates_weekends: b.operates_weekends,
      monthly_target_kwh: String(b.monthly_target_kwh),
      tariff: b.tariff ? String(b.tariff) : "",
      organization: String(b.organization),
      notes: b.notes || "",
    });
    setModalOpen(true);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      const payload = {
        ...form,
        area_sqm: Number(form.area_sqm),
        num_floors: Number(form.num_floors),
        operating_start_hour: Number(form.operating_start_hour),
        operating_end_hour: Number(form.operating_end_hour),
        monthly_target_kwh: Number(form.monthly_target_kwh),
        tariff: form.tariff ? Number(form.tariff) : null,
        organization: form.organization ? Number(form.organization) : undefined,
      };
      if (editing) {
        await api.patch(`/buildings/${editing.id}/`, payload);
        toast.push("Building updated successfully.", "success");
      } else {
        await api.post("/buildings/", payload);
        toast.push("Building created successfully.", "success");
      }
      setModalOpen(false);
      load();
    } catch (err) {
      toast.push(extractApiError(err, "Failed to save building."), "error");
    } finally {
      setSaving(false);
    }
  };

  const confirmDelete = async () => {
    if (!toDelete) return;
    try {
      await api.delete(`/buildings/${toDelete.id}/`);
      toast.push("Building deleted.", "success");
      setToDelete(null);
      load();
    } catch (err) {
      toast.push(extractApiError(err, "Could not delete building."), "error");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Buildings"
        subtitle="Manage properties, operating schedules, tariff assignments, and monthly energy targets."
        actions={
          canWrite ? (
            <Button variant="lime" onClick={openCreate}>
              <Plus className="w-4 h-4" /> Add Building
            </Button>
          ) : null
        }
      />

      <Card className="p-4 flex flex-wrap gap-3 items-end">
        <div className="flex-1 min-w-[200px]">
          <Input
            label="Search"
            placeholder="Search by name, city, or code..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && load()}
          />
        </div>
        <div className="w-48">
          <Select label="Building Type" value={typeFilter} onChange={(e) => setTypeFilter(e.target.value)}>
            <option value="">All Types</option>
            <option value="office">Office</option>
            <option value="commercial">Commercial</option>
            <option value="educational">Educational</option>
            <option value="industrial">Industrial</option>
            <option value="hospital">Hospital</option>
            <option value="residential">Residential</option>
          </Select>
        </div>
        <Button variant="secondary" onClick={load}>Filter</Button>
      </Card>

      {loading ? (
        <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">
          {Array.from({ length: 3 }).map((_, i) => <SkeletonBlock key={i} className="h-52" />)}
        </div>
      ) : buildings.length === 0 ? (
        <EmptyState
          icon={<Building2 className="w-6 h-6" />}
          title="No buildings found"
          description="Add your first building to start tracking floors, zones, equipment, and electricity readings."
          action={canWrite ? <Button variant="lime" onClick={openCreate}><Plus className="w-4 h-4" /> Add Building</Button> : undefined}
        />
      ) : (
        <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-5">
          {buildings.map((b) => {
            const pct = Number(b.monthly_target_kwh) > 0 ? Math.min(130, (b.total_kwh / Number(b.monthly_target_kwh)) * 100) : 0;
            return (
              <Card key={b.id} className="p-5 flex flex-col justify-between hover:shadow-elevated transition-all">
                <div>
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <Badge variant="dark" className="capitalize mb-2">{b.building_type}</Badge>
                      <h3 className="font-display font-bold text-lg text-forest-900">{b.name}</h3>
                      <p className="text-xs text-sage-500">{b.city || b.address || b.organization_name}</p>
                    </div>
                    {canWrite && (
                      <div className="flex gap-1">
                        <button onClick={() => openEdit(b)} className="p-1.5 rounded-lg text-sage-500 hover:bg-sage-100 hover:text-forest-900" aria-label="Edit building">
                          <Edit2 className="w-4 h-4" />
                        </button>
                        <button onClick={() => setToDelete(b)} className="p-1.5 rounded-lg text-sage-500 hover:bg-red-50 hover:text-red-600" aria-label="Delete building">
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    )}
                  </div>

                  <div className="mt-4 grid grid-cols-3 gap-2 text-center rounded-xl bg-ivory-50 border border-sage-200/70 p-3">
                    <div>
                      <p className="text-xs font-bold text-forest-900 tabular-nums">{b.floor_count}</p>
                      <p className="text-[10px] text-sage-500">Floors</p>
                    </div>
                    <div>
                      <p className="text-xs font-bold text-forest-900 tabular-nums">{b.equipment_count}</p>
                      <p className="text-[10px] text-sage-500">Assets</p>
                    </div>
                    <div>
                      <p className="text-xs font-bold text-red-600 tabular-nums">{b.open_anomalies}</p>
                      <p className="text-[10px] text-sage-500">Open Alerts</p>
                    </div>
                  </div>

                  <div className="mt-4">
                    <div className="flex justify-between text-xs mb-1">
                      <span className="text-sage-600">Recorded vs Target</span>
                      <span className="font-semibold text-forest-900 tabular-nums">
                        {formatKwh(b.total_kwh)} / {formatKwh(b.monthly_target_kwh)}
                      </span>
                    </div>
                    <div className="h-2 rounded-full bg-sage-100 overflow-hidden">
                      <div
                        className={`h-full rounded-full ${pct > 100 ? "bg-red-500" : "bg-forest-700"}`}
                        style={{ width: `${Math.min(100, pct)}%` }}
                      />
                    </div>
                  </div>
                </div>

                <div className="mt-4 pt-3 border-t border-sage-100 flex items-center justify-between text-[11px] text-sage-500">
                  <span>{String(b.operating_start_hour).padStart(2, "0")}:00–{String(b.operating_end_hour).padStart(2, "0")}:00 {b.operates_weekends ? "(7 days)" : "(Mon–Fri)"}</span>
                  <span className="font-medium text-forest-800">{Number(b.area_sqm).toLocaleString()} m²</span>
                </div>
              </Card>
            );
          })}
        </div>
      )}

      <Modal open={modalOpen} title={editing ? "Edit Building" : "Add Building"} onClose={() => setModalOpen(false)} wide>
        <form onSubmit={handleSave} className="space-y-4">
          <div className="grid sm:grid-cols-2 gap-4">
            <Input label="Building Name" required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
            <Input label="Building Code" placeholder="WW-01" value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value })} />
            <Select label="Building Type" value={form.building_type} onChange={(e) => setForm({ ...form, building_type: e.target.value })}>
              <option value="office">Office</option>
              <option value="commercial">Commercial</option>
              <option value="educational">Educational</option>
              <option value="industrial">Industrial</option>
              <option value="hospital">Hospital</option>
              <option value="residential">Residential</option>
            </Select>
            <Input label="City" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} />
            <Input label="Area (m²)" type="number" min="1" required value={form.area_sqm} onChange={(e) => setForm({ ...form, area_sqm: e.target.value })} />
            <Input label="Number of Floors" type="number" min="1" required value={form.num_floors} onChange={(e) => setForm({ ...form, num_floors: e.target.value })} />
            <Input label="Operating Start Hour (0-23)" type="number" min="0" max="23" required value={form.operating_start_hour} onChange={(e) => setForm({ ...form, operating_start_hour: e.target.value })} />
            <Input label="Operating End Hour (1-24)" type="number" min="1" max="24" required value={form.operating_end_hour} onChange={(e) => setForm({ ...form, operating_end_hour: e.target.value })} />
            <Input label="Monthly Target (kWh)" type="number" min="0" required value={form.monthly_target_kwh} onChange={(e) => setForm({ ...form, monthly_target_kwh: e.target.value })} />
            <Select label="Tariff Schedule" value={form.tariff} onChange={(e) => setForm({ ...form, tariff: e.target.value })}>
              <option value="">Default org tariff</option>
              {tariffs.map((t) => <option key={t.id} value={t.id}>{t.name} ({t.currency} {t.base_rate_per_kwh}/kWh)</option>)}
            </Select>
          </div>
          <label className="flex items-center gap-2 text-sm text-charcoal-800">
            <input type="checkbox" checked={form.operates_weekends} onChange={(e) => setForm({ ...form, operates_weekends: e.target.checked })} className="rounded accent-forest-900" />
            Operates on weekends
          </label>
          <Input label="Address" value={form.address} onChange={(e) => setForm({ ...form, address: e.target.value })} />
          <Textarea label="Notes" value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} />
          <div className="flex justify-end gap-2 pt-2">
            <Button type="button" variant="secondary" onClick={() => setModalOpen(false)}>Cancel</Button>
            <Button type="submit" variant="lime" disabled={saving}>{saving ? "Saving..." : editing ? "Save Changes" : "Create Building"}</Button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        open={Boolean(toDelete)}
        title="Delete Building"
        message={`Are you sure you want to delete "${toDelete?.name}"? Associated floors, zones, and readings will also be removed.`}
        confirmLabel="Delete"
        onCancel={() => setToDelete(null)}
        onConfirm={confirmDelete}
      />
    </div>
  );
};
