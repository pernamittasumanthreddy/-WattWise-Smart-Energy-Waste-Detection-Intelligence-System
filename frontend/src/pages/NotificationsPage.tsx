import React, { useEffect, useState } from "react";
import { Bell, CheckCheck } from "lucide-react";
import { api, extractApiError } from "@/services/api";
import { useToast } from "@/hooks/useToast";
import { NotificationItem } from "@/types";
import { formatDateTime } from "@/utils/format";
import { Badge, Button, Card, EmptyState, PageHeader, severityVariant } from "@/components/ui";

export const NotificationsPage: React.FC = () => {
  const toast = useToast();
  const [items, setItems] = useState<NotificationItem[]>([]);

  const load = async () => {
    try {
      const { data } = await api.get("/notifications/?page_size=60");
      setItems(data.results || []);
    } catch (err) {
      toast.push(extractApiError(err), "error");
    }
  };

  useEffect(() => {
    load();
  }, []);

  const markRead = async (id: number) => {
    await api.post(`/notifications/${id}/mark_read/`);
    setItems((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)));
  };

  const markAll = async () => {
    await api.post("/notifications/mark_all_read/");
    setItems((prev) => prev.map((n) => ({ ...n, is_read: true })));
    toast.push("All notifications marked as read.", "success");
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Notifications Center"
        subtitle="Alerts for high consumption, overnight spikes, prediction thresholds, maintenance assignments, and recommendations."
        actions={<Button variant="secondary" onClick={markAll}><CheckCheck className="w-4 h-4" /> Mark All Read</Button>}
      />
      {items.length === 0 ? (
        <EmptyState icon={<Bell className="w-6 h-6" />} title="No notifications" description="Alerts will appear here when anomalies or maintenance updates occur." />
      ) : (
        <div className="space-y-2.5">
          {items.map((n) => (
            <Card key={n.id} className={`p-4 flex items-start justify-between gap-4 ${!n.is_read ? "border-limeaccent-500/60 bg-limeaccent-400/5" : ""}`}>
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <Badge variant={severityVariant(n.severity)}>{n.severity}</Badge>
                  <Badge variant="muted">{n.category.replace("_", " ")}</Badge>
                  {!n.is_read && <span className="h-2 w-2 rounded-full bg-limeaccent-500" />}
                </div>
                <h3 className="font-semibold text-sm text-forest-900">{n.title}</h3>
                <p className="text-xs text-sage-600 mt-0.5">{n.message}</p>
                <p className="text-[10px] text-sage-400 mt-1">{formatDateTime(n.created_at)}</p>
              </div>
              {!n.is_read && <Button variant="ghost" size="sm" onClick={() => markRead(n.id)}>Mark read</Button>}
            </Card>
          ))}
        </div>
      )}
    </div>
  );
};
