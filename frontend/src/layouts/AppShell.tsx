import React, { useEffect, useState } from "react";
import { Link, NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  Bell,
  Building2,
  ChevronLeft,
  ChevronRight,
  Cpu,
  DollarSign,
  FileBarChart2,
  Flame,
  Gauge,
  LayoutDashboard,
  Layers,
  Lightbulb,
  LogOut,
  Menu,
  ScrollText,
  Search,
  Settings,
  TrendingUp,
  Upload,
  Users,
  Wrench,
  X,
} from "lucide-react";
import { useAuth } from "@/hooks/useAuth";
import { api } from "@/services/api";
import { NotificationItem, UserRole } from "@/types";
import { cn, formatDateTime, roleLabel } from "@/utils/format";
import { Badge, Logo } from "@/components/ui";

interface NavItem {
  label: string;
  to: string;
  icon: React.FC<{ className?: string }>;
  roles?: UserRole[];
  section: string;
}

const NAV_ITEMS: NavItem[] = [
  { section: "Overview", label: "Dashboard", to: "/dashboard", icon: LayoutDashboard },
  { section: "Assets", label: "Buildings", to: "/buildings", icon: Building2 },
  { section: "Assets", label: "Floors & Zones", to: "/zones", icon: Layers },
  { section: "Assets", label: "Equipment", to: "/equipment", icon: Cpu },
  { section: "Energy Data", label: "Readings", to: "/readings", icon: Activity },
  { section: "Energy Data", label: "Data Imports", to: "/imports", icon: Upload, roles: ["super_admin", "org_admin", "facility_manager", "energy_analyst"] },
  { section: "Intelligence", label: "Anomalies", to: "/anomalies", icon: AlertTriangle },
  { section: "Intelligence", label: "Predictions", to: "/predictions", icon: TrendingUp },
  { section: "Intelligence", label: "Energy Wastage", to: "/wastage", icon: Flame },
  { section: "Intelligence", label: "Recommendations", to: "/recommendations", icon: Lightbulb },
  { section: "Operations", label: "Cost Analytics", to: "/costs", icon: DollarSign },
  { section: "Operations", label: "Maintenance", to: "/maintenance", icon: Wrench },
  { section: "Operations", label: "Reports", to: "/reports", icon: FileBarChart2 },
  { section: "Operations", label: "Notifications", to: "/notifications", icon: Bell },
  { section: "Admin", label: "Users", to: "/users", icon: Users, roles: ["super_admin", "org_admin"] },
  { section: "Admin", label: "Audit Logs", to: "/audit", icon: ScrollText, roles: ["super_admin", "org_admin", "facility_manager"] },
  { section: "Admin", label: "Settings", to: "/settings", icon: Settings },
];

export const AppShell: React.FC = () => {
  const { user, logout, hasRole } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [search, setSearch] = useState("");
  const [notifOpen, setNotifOpen] = useState(false);
  const [unread, setUnread] = useState(0);
  const [recentNotifs, setRecentNotifs] = useState<NotificationItem[]>([]);

  const visibleItems = NAV_ITEMS.filter((item) => !item.roles || hasRole(...item.roles));
  const sections = Array.from(new Set(visibleItems.map((i) => i.section)));

  const currentItem = NAV_ITEMS.find((i) => location.pathname.startsWith(i.to));

  const fetchUnread = async () => {
    try {
      const { data } = await api.get("/notifications/unread_count/");
      setUnread(data.unread_count || 0);
    } catch {
      // ignore transient
    }
  };

  useEffect(() => {
    fetchUnread();
    const id = setInterval(fetchUnread, 45000);
    return () => clearInterval(id);
  }, [location.pathname]);

  const toggleNotifs = async () => {
    const next = !notifOpen;
    setNotifOpen(next);
    if (next) {
      try {
        const { data } = await api.get("/notifications/?page_size=6");
        setRecentNotifs(data.results || []);
      } catch {
        setRecentNotifs([]);
      }
    }
  };

  const handleMarkAllRead = async () => {
    await api.post("/notifications/mark_all_read/");
    setUnread(0);
    setRecentNotifs((prev) => prev.map((n) => ({ ...n, is_read: true })));
  };

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const q = search.trim();
    if (!q) return;
    navigate(`/buildings?search=${encodeURIComponent(q)}`);
    setSearch("");
  };

  const SidebarContent = (
    <div className="flex h-full flex-col bg-forest-900 text-ivory-50">
      <div className={cn("flex items-center justify-between px-4 h-16 border-b border-forest-800/80", collapsed && "justify-center px-2")}>
        <Link to="/dashboard" onClick={() => setMobileOpen(false)}>
          <Logo dark compact={collapsed} />
        </Link>
        <button
          onClick={() => setMobileOpen(false)}
          className="lg:hidden rounded-lg p-1.5 text-sage-300 hover:bg-forest-800"
          aria-label="Close sidebar"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto px-2.5 py-4 space-y-5">
        {sections.map((section) => (
          <div key={section}>
            {!collapsed && (
              <p className="px-3 mb-1.5 text-[10px] font-semibold uppercase tracking-[0.14em] text-sage-400">
                {section}
              </p>
            )}
            <div className="space-y-0.5">
              {visibleItems
                .filter((i) => i.section === section)
                .map((item) => {
                  const Icon = item.icon;
                  return (
                    <NavLink
                      key={item.to}
                      to={item.to}
                      onClick={() => setMobileOpen(false)}
                      title={collapsed ? item.label : undefined}
                      className={({ isActive }) =>
                        cn(
                          "flex items-center gap-3 rounded-xl px-3 py-2 text-sm font-medium transition-colors",
                          collapsed && "justify-center px-2",
                          isActive
                            ? "bg-limeaccent-400 text-forest-950 font-semibold shadow-sm"
                            : "text-sage-200 hover:bg-forest-800 hover:text-ivory-50"
                        )
                      }
                    >
                      <Icon className="w-4 h-4 shrink-0" />
                      {!collapsed && <span className="truncate">{item.label}</span>}
                    </NavLink>
                  );
                })}
            </div>
          </div>
        ))}
      </nav>

      <div className="border-t border-forest-800/80 p-3 space-y-2">
        <button
          onClick={() => setCollapsed((c) => !c)}
          className="hidden lg:flex w-full items-center justify-center gap-2 rounded-xl py-2 text-xs text-sage-300 hover:bg-forest-800 hover:text-ivory-50 transition"
        >
          {collapsed ? <ChevronRight className="w-4 h-4" /> : <><ChevronLeft className="w-4 h-4" /><span>Collapse</span></>}
        </button>
        <button
          onClick={handleLogout}
          className={cn(
            "flex w-full items-center gap-2.5 rounded-xl px-3 py-2 text-sm text-sage-300 hover:bg-red-950/50 hover:text-red-200 transition",
            collapsed && "justify-center px-2"
          )}
        >
          <LogOut className="w-4 h-4 shrink-0" />
          {!collapsed && <span>Sign out</span>}
        </button>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex bg-ivory-100">
      {/* Desktop sidebar */}
      <aside className={cn("hidden lg:block shrink-0 transition-all duration-200 sticky top-0 h-screen", collapsed ? "w-[74px]" : "w-64")}>
        {SidebarContent}
      </aside>

      {/* Mobile drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="w-64 max-w-[80vw] h-full shadow-elevated">{SidebarContent}</div>
          <div className="flex-1 bg-forest-950/50" onClick={() => setMobileOpen(false)} />
        </div>
      )}

      {/* Main area */}
      <div className="flex-1 min-w-0 flex flex-col">
        <header className="sticky top-0 z-30 h-16 bg-ivory-100/90 backdrop-blur-md border-b border-sage-200/80 px-4 sm:px-6 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3 min-w-0">
            <button
              onClick={() => setMobileOpen(true)}
              className="lg:hidden rounded-xl p-2 text-forest-900 hover:bg-sage-200/70"
              aria-label="Open menu"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="hidden sm:flex items-center gap-1.5 text-xs text-sage-500 truncate">
              <Link to="/dashboard" className="hover:text-forest-900">WattWise</Link>
              <span>/</span>
              <span className="font-semibold text-forest-900 truncate">{currentItem?.label || "Workspace"}</span>
            </div>
          </div>

          <form onSubmit={handleSearchSubmit} className="hidden md:flex items-center relative max-w-xs w-full">
            <Search className="w-4 h-4 text-sage-400 absolute left-3" />
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search buildings..."
              className="w-full rounded-xl border border-sage-200 bg-white pl-9 pr-3 py-1.5 text-sm placeholder:text-sage-400 focus:border-forest-600 focus:outline-none focus:ring-2 focus:ring-limeaccent-400/40"
            />
          </form>

          <div className="flex items-center gap-2.5">
            <div className="relative">
              <button
                onClick={toggleNotifs}
                className="relative rounded-xl p-2 text-forest-900 hover:bg-sage-200/70 transition"
                aria-label="Notifications"
              >
                <Bell className="w-5 h-5" />
                {unread > 0 && (
                  <span className="absolute -top-0.5 -right-0.5 flex h-4 min-w-[16px] items-center justify-center rounded-full bg-red-600 px-1 text-[10px] font-bold text-white">
                    {unread > 9 ? "9+" : unread}
                  </span>
                )}
              </button>
              {notifOpen && (
                <div className="absolute right-0 mt-2 w-80 max-w-[90vw] rounded-2xl bg-white border border-sage-200 shadow-elevated overflow-hidden z-40">
                  <div className="flex items-center justify-between px-4 py-3 border-b border-sage-200">
                    <span className="text-sm font-semibold text-forest-900">Notifications</span>
                    <button onClick={handleMarkAllRead} className="text-xs text-forest-700 hover:underline">
                      Mark all read
                    </button>
                  </div>
                  <div className="max-h-72 overflow-y-auto divide-y divide-sage-100">
                    {recentNotifs.length === 0 ? (
                      <p className="p-4 text-xs text-sage-500 text-center">You're all caught up.</p>
                    ) : (
                      recentNotifs.map((n) => (
                        <div key={n.id} className={cn("p-3 text-xs", !n.is_read && "bg-limeaccent-400/10")}>
                          <p className="font-semibold text-forest-900">{n.title}</p>
                          <p className="mt-0.5 text-sage-600 line-clamp-2">{n.message}</p>
                          <p className="mt-1 text-[10px] text-sage-400">{formatDateTime(n.created_at)}</p>
                        </div>
                      ))
                    )}
                  </div>
                  <Link
                    to="/notifications"
                    onClick={() => setNotifOpen(false)}
                    className="block text-center py-2.5 text-xs font-semibold text-forest-900 bg-ivory-50 hover:bg-sage-100 border-t border-sage-200"
                  >
                    Open Notification Center
                  </Link>
                </div>
              )}
            </div>

            <Link
              to="/settings"
              className="flex items-center gap-2.5 rounded-xl bg-white border border-sage-200/80 pl-2 pr-3 py-1.5 hover:border-sage-300 transition"
            >
              <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-forest-900 text-limeaccent-400 text-xs font-bold">
                {(user?.first_name?.[0] || user?.email?.[0] || "W").toUpperCase()}
              </div>
              <div className="hidden sm:block text-left leading-tight">
                <p className="text-xs font-semibold text-forest-900 max-w-[130px] truncate">
                  {user?.full_name || user?.email}
                </p>
                <p className="text-[10px] text-sage-500">{roleLabel(user?.role)}</p>
              </div>
            </Link>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-[1480px] w-full mx-auto">
          <Outlet />
        </main>

        <footer className="px-6 py-3 border-t border-sage-200/60 flex flex-wrap items-center justify-between gap-2 text-[11px] text-sage-500">
          <span>WattWise — Smart Energy Waste Detection & Intelligence System</span>
          <div className="flex items-center gap-3">
            <Badge variant="muted" className="text-[10px] py-0">
              <Gauge className="w-3 h-3" /> {user?.organization_name || "Workspace"}
            </Badge>
            <a href="/api/docs/" target="_blank" rel="noreferrer" className="hover:text-forest-900 flex items-center gap-1">
              <BarChart3 className="w-3 h-3" /> API Docs
            </a>
          </div>
        </footer>
      </div>
    </div>
  );
};
