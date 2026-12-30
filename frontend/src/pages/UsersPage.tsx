import React, { useEffect, useState } from "react";
import { Plus, Users } from "lucide-react";
import { api, extractApiError } from "@/services/api";
import { useAuth } from "@/hooks/useAuth";
import { useToast } from "@/hooks/useToast";
import { User } from "@/types";
import { formatDateTime, roleLabel } from "@/utils/format";
import { Badge, Button, Card, EmptyState, Input, Modal, PageHeader, Select } from "@/components/ui";

export const UsersPage: React.FC = () => {
  const { hasRole } = useAuth();
  const canManage = hasRole("super_admin", "org_admin");
  const toast = useToast();
  const [users, setUsers] = useState<User[]>([]);
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState({ email: "", first_name: "", last_name: "", role: "energy_analyst", password: "", job_title: "" });

  const load = async () => {
    try {
      const { data } = await api.get("/users/?page_size=100");
      setUsers(data.results || []);
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  useEffect(() => {
    load();
  }, []);

  const createUser = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/users/", form);
      toast.push("User created.", "success");
      setModalOpen(false);
      setForm({ email: "", first_name: "", last_name: "", role: "energy_analyst", password: "", job_title: "" });
      load();
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  const toggleActive = async (id: number) => {
    try {
      await api.post(`/users/${id}/toggle_active/`);
      toast.push("User status updated.", "success");
      load();
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  if (!canManage) {
    return <EmptyState icon={<Users className="w-6 h-6" />} title="Restricted access" description="User management is available to Organization and Super Administrators." />;
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Users & Roles"
        subtitle="Manage team members, assign RBAC roles, and activate or deactivate accounts."
        actions={<Button variant="lime" onClick={() => setModalOpen(true)}><Plus className="w-4 h-4" /> Add User</Button>}
      />

      <Card className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-ivory-50 text-left text-xs uppercase tracking-wider text-sage-500 border-b border-sage-200">
            <tr>
              <th className="px-4 py-3">User</th>
              <th className="px-4 py-3">Role</th>
              <th className="px-4 py-3">Organization</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3">Last Login</th>
              <th className="px-4 py-3 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-sage-100">
            {users.map((u) => (
              <tr key={u.id}>
                <td className="px-4 py-3">
                  <p className="font-semibold text-forest-900">{u.full_name}</p>
                  <p className="text-xs text-sage-500">{u.email}</p>
                </td>
                <td className="px-4 py-3"><Badge variant="dark">{roleLabel(u.role)}</Badge></td>
                <td className="px-4 py-3 text-xs text-sage-600">{u.organization_name || "—"}</td>
                <td className="px-4 py-3"><Badge variant={u.is_active ? "success" : "danger"}>{u.is_active ? "Active" : "Inactive"}</Badge></td>
                <td className="px-4 py-3 text-xs text-sage-500">{formatDateTime(u.last_login)}</td>
                <td className="px-4 py-3 text-right">
                  <Button variant="secondary" size="sm" onClick={() => toggleActive(u.id)}>
                    {u.is_active ? "Deactivate" : "Activate"}
                  </Button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>

      <Modal open={modalOpen} title="Invite / Create User" onClose={() => setModalOpen(false)}>
        <form onSubmit={createUser} className="space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <Input label="First name" required value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} />
            <Input label="Last name" required value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} />
          </div>
          <Input label="Email" type="email" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          <div className="grid grid-cols-2 gap-3">
            <Select label="Role" value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })}>
              <option value="energy_analyst">Energy Analyst</option>
              <option value="facility_manager">Facility Manager</option>
              <option value="org_admin">Organization Admin</option>
              <option value="building_operator">Building Operator</option>
            </Select>
            <Input label="Temporary Password" type="password" minLength={8} required value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
          </div>
          <Input label="Job Title" value={form.job_title} onChange={(e) => setForm({ ...form, job_title: e.target.value })} />
          <div className="flex justify-end gap-2">
            <Button type="button" variant="secondary" onClick={() => setModalOpen(false)}>Cancel</Button>
            <Button type="submit" variant="lime">Create User</Button>
          </div>
        </form>
      </Modal>
    </div>
  );
};
