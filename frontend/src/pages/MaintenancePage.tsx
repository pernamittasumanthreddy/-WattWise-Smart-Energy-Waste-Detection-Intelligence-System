import React, { useEffect, useState } from "react";
import { Plus, Wrench } from "lucide-react";
import { api, extractApiError } from "@/services/api";
import { useToast } from "@/hooks/useToast";
import { Building, Equipment, MaintenanceTask, User } from "@/types";
import { formatDate } from "@/utils/format";
import { Badge, Button, Card, EmptyState, Input, Modal, PageHeader, Select, Textarea, severityVariant, statusVariant } from "@/components/ui";

export const MaintenancePage: React.FC = () => {
  const toast = useToast();
  const [tasks, setTasks] = useState<MaintenanceTask[]>([]);
  const [buildings, setBuildings] = useState<Building[]>([]);
  const [equipment, setEquipment] = useState<Equipment[]>([]);
  const [users, setUsers] = useState<User[]>([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [modalOpen, setModalOpen] = useState(false);

  const [form, setForm] = useState({ building: "", equipment: "", assigned_to: "", title: "", description: "", priority: "medium", due_date: "" });

  const load = async () => {
    try {
      const params: Record<string, string> = { page_size: "60" };
      if (statusFilter) params.status = statusFilter;
      const [t, b, e, u] = await Promise.all([
        api.get("/maintenance/tasks/", { params }),
        api.get("/buildings/?page_size=100"),
        api.get("/equipment/?page_size=100"),
        api.get("/users/?page_size=100"),
      ]);
      setTasks(t.data.results || []);
      setBuildings(b.data.results || []);
      setEquipment(e.data.results || []);
      setUsers(u.data.results || []);
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  useEffect(() => {
    load();
  }, [statusFilter]);

  const createTask = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/maintenance/tasks/", {
        building: Number(form.building),
        equipment: form.equipment ? Number(form.equipment) : null,
        assigned_to: form.assigned_to ? Number(form.assigned_to) : null,
        title: form.title,
        description: form.description,
        priority: form.priority,
        due_date: form.due_date || null,
      });
      toast.push("Maintenance task created.", "success");
      setModalOpen(false);
      load();
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  const updateStatus = async (id: number, status: string) => {
    try {
      await api.patch(`/maintenance/tasks/${id}/`, { status });
      toast.push("Task status updated.", "success");
      load();
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Maintenance Management"
        subtitle="Assign equipment inspections, link tasks to energy anomalies, and track pending vs completed service records."
        actions={
          <Button variant="lime" onClick={() => { setForm({ ...form, building: String(buildings[0]?.id || "") }); setModalOpen(true); }}>
            <Plus className="w-4 h-4" /> New Task
          </Button>
        }
      />

      <Card className="p-4 max-w-xs">
        <Select label="Status Filter" value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
          <option value="">All Tasks</option>
          <option value="pending">Pending</option>
          <option value="in_progress">In Progress</option>
          <option value="on_hold">On Hold</option>
          <option value="completed">Completed</option>
        </Select>
      </Card>

      {tasks.length === 0 ? (
        <EmptyState icon={<Wrench className="w-6 h-6" />} title="No maintenance tasks" description="Create a task or convert any flagged anomaly into an assigned inspection." />
      ) : (
        <div className="space-y-3">
          {tasks.map((t) => (
            <Card key={t.id} className="p-5 flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div className="space-y-1.5 flex-1">
                <div className="flex flex-wrap gap-1.5 items-center">
                  <Badge variant={severityVariant(t.priority)} className="uppercase">{t.priority}</Badge>
                  <Badge variant={statusVariant(t.status)} className="capitalize">{t.status.replace("_", " ")}</Badge>
                  {t.anomaly && <Badge variant="dark">Linked Anomaly #{t.anomaly}</Badge>}
                </div>
                <h3 className="font-display font-bold text-base text-forest-900">{t.title}</h3>
                <p className="text-xs text-sage-600">
                  {t.building_name} {t.equipment_name ? `· ${t.equipment_name}` : ""} · Assigned to: <strong>{t.assigned_to_name || "Unassigned"}</strong> · Due: {formatDate(t.due_date)}
                </p>
                {t.description && <p className="text-xs text-charcoal-700">{t.description}</p>}
              </div>
              <div className="w-44 shrink-0">
                <Select value={t.status} onChange={(e) => updateStatus(t.id, e.target.value)}>
                  <option value="pending">Pending</option>
                  <option value="in_progress">In Progress</option>
                  <option value="on_hold">On Hold</option>
                  <option value="completed">Completed</option>
                  <option value="cancelled">Cancelled</option>
                </Select>
              </div>
            </Card>
          ))}
        </div>
      )}

      <Modal open={modalOpen} title="Create Maintenance Task" onClose={() => setModalOpen(false)}>
        <form onSubmit={createTask} className="space-y-4">
          <Input label="Task Title" required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <Select label="Building" required value={form.building} onChange={(e) => setForm({ ...form, building: e.target.value, equipment: "" })}>
              {buildings.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}
            </Select>
            <Select label="Equipment (optional)" value={form.equipment} onChange={(e) => setForm({ ...form, equipment: e.target.value })}>
              <option value="">None</option>
              {equipment.filter((x) => String(x.building) === form.building).map((x) => <option key={x.id} value={x.id}>{x.name}</option>)}
            </Select>
            <Select label="Assign To" value={form.assigned_to} onChange={(e) => setForm({ ...form, assigned_to: e.target.value })}>
              <option value="">Unassigned</option>
              {users.map((u) => <option key={u.id} value={u.id}>{u.full_name} ({u.role})</option>)}
            </Select>
            <Select label="Priority" value={form.priority} onChange={(e) => setForm({ ...form, priority: e.target.value })}>
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
              <option value="critical">Critical</option>
            </Select>
          </div>
          <Input label="Due Date" type="date" value={form.due_date} onChange={(e) => setForm({ ...form, due_date: e.target.value })} />
          <Textarea label="Description" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
          <div className="flex justify-end gap-2">
            <Button type="button" variant="secondary" onClick={() => setModalOpen(false)}>Cancel</Button>
            <Button type="submit" variant="lime">Create Task</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
