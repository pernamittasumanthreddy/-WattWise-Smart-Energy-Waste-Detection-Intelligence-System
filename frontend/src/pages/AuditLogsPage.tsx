import React, { useEffect, useState } from "react";
import { ScrollText } from "lucide-react";
import { api, extractApiError } from "@/services/api";
import { useAuth } from "@/hooks/useAuth";
import { useToast } from "@/hooks/useToast";
import { AuditLogItem } from "@/types";
import { formatDateTime } from "@/utils/format";
import { Badge, Card, EmptyState, Input, PageHeader } from "@/components/ui";

export const AuditLogsPage: React.FC = () => {
  const { hasRole } = useAuth();
  const allowed = hasRole("super_admin", "org_admin", "facility_manager");
  const toast = useToast();
  const [logs, setLogs] = useState<AuditLogItem[]>([]);
  const [search, setSearch] = useState("");

  const load = async () => {
    try {
      const params: Record<string, string> = { page_size: "100" };
      if (search) params.search = search;
      const { data } = await api.get("/audit/", { params });
      setLogs(data.results || []);
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  useEffect(() => {
    if (allowed) load();
  }, [allowed]);

  if (!allowed) {
    return <EmptyState icon={<ScrollText className="w-6 h-6" />} title="Restricted access" description="Audit logs are visible only to Administrators and Facility Managers." />;
  }

  return (
    <div className="space-y-6">
      <PageHeader title="Audit & Activity Logs" subtitle="Traceable record of authentication, dataset imports, ML runs, anomaly reviews, maintenance updates, and report exports." />
      <Card className="p-4 max-w-sm">
        <Input label="Search action or user" placeholder="e.g. anomaly, reading, login..." value={search} onChange={(e) => setSearch(e.target.value)} onKeyDown={(e) => e.key === "Enter" && load()} />
      </Card>
      <Card className="overflow-x-auto">
        <table className="w-full text-xs">
          <thead className="bg-ivory-50 text-left uppercase tracking-wider text-sage-500 border-b border-sage-200">
            <tr>
              <th className="px-4 py-3">Timestamp</th>
              <th className="px-4 py-3">Action</th>
              <th className="px-4 py-3">Actor</th>
              <th className="px-4 py-3">Entity</th>
              <th className="px-4 py-3">IP</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-sage-100">
            {logs.map((l) => (
              <tr key={l.id} className="hover:bg-ivory-50/60">
                <td className="px-4 py-2.5 tabular-nums text-sage-500">{formatDateTime(l.created_at)}</td>
                <td className="px-4 py-2.5"><Badge variant="default" className="font-mono text-[10px]">{l.action}</Badge></td>
                <td className="px-4 py-2.5 text-forest-900 font-medium">{l.user_email || "System"}</td>
                <td className="px-4 py-2.5 text-sage-600">{l.entity_type} {l.entity_id ? `#${l.entity_id}` : ""}</td>
                <td className="px-4 py-2.5 text-sage-400 font-mono">{l.ip_address || "—"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
    </div>
  );
};
