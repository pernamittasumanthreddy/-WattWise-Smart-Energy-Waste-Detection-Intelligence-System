import React, { useEffect, useState } from "react";
import { api, extractApiError } from "@/services/api";
import { useAuth } from "@/hooks/useAuth";
import { useToast } from "@/hooks/useToast";
import { Organization } from "@/types";
import { formatDateTime, roleLabel } from "@/utils/format";
import { Badge, Button, Card, Input, PageHeader } from "@/components/ui";

export const SettingsPage: React.FC = () => {
  const { user, refreshUser, hasRole } = useAuth();
  const toast = useToast();

  const [profile, setProfile] = useState({ first_name: user?.first_name || "", last_name: user?.last_name || "", job_title: user?.job_title || "", phone: user?.phone || "" });
  const [passwords, setPasswords] = useState({ current_password: "", new_password: "" });
  const [history, setHistory] = useState<Array<{ id: number; ip_address: string | null; success: boolean; created_at: string }>>([]);
  const [org, setOrg] = useState<Organization | null>(null);

  useEffect(() => {
    api.get("/auth/login-history/?page_size=8").then(({ data }) => setHistory(data.results || [])).catch(() => {});
    api.get("/organizations/?page_size=1").then(({ data }) => setOrg((data.results || [])[0] || null)).catch(() => {});
  }, []);

  const saveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.patch("/auth/me/", profile);
      await refreshUser();
      toast.push("Profile updated.", "success");
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  const changePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post("/auth/change-password/", passwords);
      toast.push("Password updated successfully.", "success");
      setPasswords({ current_password: "", new_password: "" });
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  const saveOrg = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!org) return;
    try {
      await api.patch(`/organizations/${org.id}/`, {
        monthly_energy_target_kwh: Number(org.monthly_energy_target_kwh),
        monthly_budget: Number(org.monthly_budget),
        reporting_period: org.reporting_period,
      });
      toast.push("Organization targets updated.", "success");
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader title="Profile & Workspace Settings" subtitle="Manage your account details, password security, login history, and organization targets." />

      <div className="grid lg:grid-cols-2 gap-6">
        <Card className="p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-display font-bold text-lg text-forest-900">Your Profile</h2>
            <Badge variant="dark">{roleLabel(user?.role)}</Badge>
          </div>
          <form onSubmit={saveProfile} className="space-y-4">
            <div className="grid grid-cols-2 gap-3">
              <Input label="First Name" value={profile.first_name} onChange={(e) => setProfile({ ...profile, first_name: e.target.value })} />
              <Input label="Last Name" value={profile.last_name} onChange={(e) => setProfile({ ...profile, last_name: e.target.value })} />
            </div>
            <Input label="Email" disabled value={user?.email || ""} />
            <div className="grid grid-cols-2 gap-3">
              <Input label="Job Title" value={profile.job_title} onChange={(e) => setProfile({ ...profile, job_title: e.target.value })} />
              <Input label="Phone" value={profile.phone} onChange={(e) => setProfile({ ...profile, phone: e.target.value })} />
            </div>
            <Button type="submit" variant="primary">Save Profile</Button>
          </form>
        </Card>

        <Card className="p-6">
          <h2 className="font-display font-bold text-lg text-forest-900 mb-4">Change Password</h2>
          <form onSubmit={changePassword} className="space-y-4">
            <Input label="Current Password" type="password" required value={passwords.current_password} onChange={(e) => setPasswords({ ...passwords, current_password: e.target.value })} />
            <Input label="New Password (min 8 chars)" type="password" minLength={8} required value={passwords.new_password} onChange={(e) => setPasswords({ ...passwords, new_password: e.target.value })} />
            <Button type="submit" variant="lime">Update Password</Button>
          </form>
        </Card>

        {org && hasRole("super_admin", "org_admin") && (
          <Card className="p-6">
            <h2 className="font-display font-bold text-lg text-forest-900 mb-4">Organization Targets — {org.name}</h2>
            <form onSubmit={saveOrg} className="space-y-4">
              <Input label="Monthly Energy Target (kWh)" type="number" value={org.monthly_energy_target_kwh} onChange={(e) => setOrg({ ...org, monthly_energy_target_kwh: e.target.value })} />
              <Input label={`Monthly Budget (${org.currency})`} type="number" value={org.monthly_budget} onChange={(e) => setOrg({ ...org, monthly_budget: e.target.value })} />
              <Button type="submit" variant="primary">Save Targets</Button>
            </form>
          </Card>
        )}

        <Card className="p-6">
          <h2 className="font-display font-bold text-lg text-forest-900 mb-4">Recent Login History</h2>
          <div className="divide-y divide-sage-100 text-xs">
            {history.length === 0 ? (
              <p className="text-sage-500">No login records yet.</p>
            ) : (
              history.map((h) => (
                <div key={h.id} className="py-2.5 flex items-center justify-between">
                  <span className="text-charcoal-800">{formatDateTime(h.created_at)}</span>
                  <span className="font-mono text-sage-500">{h.ip_address || "local"}</span>
                  <Badge variant={h.success ? "success" : "danger"}>{h.success ? "Success" : "Failed"}</Badge>
                </div>
              ))
            )}
          </div>
        </Card>
      </div>
    </div>
  );
};
