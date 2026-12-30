import React from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { MotionConfig } from "framer-motion";
import { ErrorBoundary } from "@/components/ErrorBoundary";
import { AuthProvider, useAuth } from "@/hooks/useAuth";
import { ToastProvider } from "@/hooks/useToast";
import { AppShell } from "@/layouts/AppShell";
import { LandingPage } from "@/pages/LandingPage";
import { LoginPage } from "@/pages/LoginPage";
import { RegisterPage } from "@/pages/RegisterPage";
import { ForgotPasswordPage } from "@/pages/ForgotPasswordPage";
import { DashboardPage } from "@/pages/DashboardPage";
import { BuildingsPage } from "@/pages/BuildingsPage";
import { ZonesPage } from "@/pages/ZonesPage";
import { EquipmentPage } from "@/pages/EquipmentPage";
import { ReadingsPage } from "@/pages/ReadingsPage";
import { ImportsPage } from "@/pages/ImportsPage";
import { AnomaliesPage } from "@/pages/AnomaliesPage";
import { PredictionsPage } from "@/pages/PredictionsPage";
import { WastagePage } from "@/pages/WastagePage";
import { RecommendationsPage } from "@/pages/RecommendationsPage";
import { CostsPage } from "@/pages/CostsPage";
import { MaintenancePage } from "@/pages/MaintenancePage";
import { ReportsPage } from "@/pages/ReportsPage";
import { NotificationsPage } from "@/pages/NotificationsPage";
import { UsersPage } from "@/pages/UsersPage";
import { AuditLogsPage } from "@/pages/AuditLogsPage";
import { SettingsPage } from "@/pages/SettingsPage";

const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-ivory-100 text-forest-900 font-display text-sm">
        Loading WattWise workspace...
      </div>
    );
  }
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
};

export const App: React.FC = () => (
  <ErrorBoundary>
    <MotionConfig reducedMotion="user">
      <ToastProvider>
        <AuthProvider>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/forgot-password" element={<ForgotPasswordPage />} />

            <Route
              element={
                <ProtectedRoute>
                  <AppShell />
                </ProtectedRoute>
              }
            >
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/buildings" element={<BuildingsPage />} />
              <Route path="/zones" element={<ZonesPage />} />
              <Route path="/equipment" element={<EquipmentPage />} />
              <Route path="/readings" element={<ReadingsPage />} />
              <Route path="/imports" element={<ImportsPage />} />
              <Route path="/anomalies" element={<AnomaliesPage />} />
              <Route path="/predictions" element={<PredictionsPage />} />
              <Route path="/wastage" element={<WastagePage />} />
              <Route path="/recommendations" element={<RecommendationsPage />} />
              <Route path="/costs" element={<CostsPage />} />
              <Route path="/maintenance" element={<MaintenancePage />} />
              <Route path="/reports" element={<ReportsPage />} />
              <Route path="/notifications" element={<NotificationsPage />} />
              <Route path="/users" element={<UsersPage />} />
              <Route path="/audit" element={<AuditLogsPage />} />
              <Route path="/settings" element={<SettingsPage />} />
            </Route>

            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </AuthProvider>
      </ToastProvider>
    </MotionConfig>
  </ErrorBoundary>
);

export default App;
