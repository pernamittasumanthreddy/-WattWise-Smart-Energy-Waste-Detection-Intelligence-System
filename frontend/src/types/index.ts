export type UserRole =
  | "super_admin"
  | "org_admin"
  | "facility_manager"
  | "energy_analyst"
  | "building_operator";

export interface User {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
  full_name: string;
  role: UserRole;
  job_title: string;
  phone: string;
  primary_organization: number | null;
  organization_name: string | null;
  is_active: boolean;
  last_login: string | null;
  created_at: string;
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface Organization {
  id: number;
  name: string;
  slug: string;
  industry: string;
  address: string;
  contact_email: string;
  monthly_energy_target_kwh: string | number;
  monthly_budget: string | number;
  reporting_period: "monthly" | "quarterly" | "yearly";
  currency: string;
  is_active: boolean;
  building_count: number;
  member_count: number;
}

export interface Building {
  id: number;
  organization: number;
  organization_name: string;
  name: string;
  code: string;
  address: string;
  city: string;
  building_type: "residential" | "commercial" | "educational" | "industrial" | "hospital" | "office";
  category: string;
  area_sqm: string | number;
  num_floors: number;
  operating_start_hour: number;
  operating_end_hour: number;
  operates_weekends: boolean;
  tariff: number | null;
  tariff_name: string | null;
  effective_rate: number;
  monthly_target_kwh: string | number;
  notes: string;
  is_active: boolean;
  floor_count: number;
  equipment_count: number;
  total_kwh: number;
  open_anomalies: number;
}

export interface Floor {
  id: number;
  building: number;
  building_name: string;
  name: string;
  floor_number: number;
  area_sqm: string | number;
  monthly_target_kwh: string | number | null;
  zone_count: number;
  total_kwh: number;
}

export interface Zone {
  id: number;
  floor: number;
  floor_name: string;
  building_id: number;
  building_name: string;
  name: string;
  zone_type: string;
  area_sqm: string | number;
  monthly_target_kwh: string | number | null;
  description: string;
  room_count: number;
  equipment_count: number;
  total_kwh: number;
}

export interface Room {
  id: number;
  zone: number;
  zone_name: string;
  floor_name: string;
  building_name: string;
  name: string;
  room_number: string;
  occupancy_capacity: number;
  area_sqm: string | number;
}

export interface Equipment {
  id: number;
  building: number;
  building_name: string;
  floor: number | null;
  floor_name: string | null;
  zone: number | null;
  zone_name: string | null;
  name: string;
  asset_tag: string;
  category: string;
  category_label: string;
  manufacturer: string;
  model_number: string;
  rated_power_kw: string | number;
  expected_daily_hours: string | number;
  expected_monthly_kwh: string | number;
  actual_kwh: number;
  anomaly_count: number;
  efficiency_score: number;
  status: "active" | "maintenance" | "idle" | "decommissioned";
  installed_date: string | null;
  last_maintenance_date: string | null;
  notes: string;
}

export interface EnergyReading {
  id: number;
  building: number;
  building_name: string;
  floor: number | null;
  floor_name: string | null;
  zone: number | null;
  zone_name: string | null;
  equipment: number | null;
  equipment_name: string | null;
  timestamp: string;
  kwh: number;
  voltage: number | null;
  current: number | null;
  power_kw: number | null;
  power_factor: number | null;
  operating_state: string;
  source: string;
  is_synthetic: boolean;
  notes: string;
}

export interface DatasetImport {
  id: number;
  organization: number;
  organization_name: string;
  building: number | null;
  building_name: string | null;
  uploaded_by_name: string | null;
  file_name: string;
  file_type: string;
  status: string;
  total_rows: number;
  imported_rows: number;
  duplicate_rows: number;
  failed_rows: number;
  error_report: Array<{ row: number; error: string }>;
  is_synthetic: boolean;
  notes: string;
  created_at: string;
}

export interface AnomalyReview {
  id: number;
  reviewer_name: string | null;
  decision: string;
  notes: string;
  root_cause_notes: string;
  feedback_for_retraining: boolean;
  created_at: string;
}

export interface AnomalyDetection {
  id: number;
  building: number;
  building_name: string;
  floor_name: string | null;
  zone_name: string | null;
  equipment: number | null;
  equipment_name: string | null;
  model_version_label: string | null;
  detected_at: string;
  observed_kwh: number;
  baseline_kwh: number;
  deviation_pct: number;
  anomaly_score: number;
  severity: "low" | "medium" | "high" | "critical";
  status: "open" | "investigating" | "resolved" | "false_positive";
  summary: string;
  contributing_indicators: string[];
  is_synthetic: boolean;
  reviews: AnomalyReview[];
}

export interface WasteFinding {
  id: number;
  building: number;
  building_name: string;
  floor_name: string | null;
  zone_name: string | null;
  equipment_name: string | null;
  pattern_type: string;
  pattern_label: string;
  classification: "possible_waste" | "confirmed_waste";
  classification_label: string;
  detected_date: string;
  observed_kwh: number;
  expected_baseline_kwh: number;
  estimated_excess_kwh: number;
  estimated_excess_cost: number;
  severity: "low" | "medium" | "high" | "critical";
  status: string;
  suggested_investigation: string;
  evidence_summary: string;
  is_synthetic: boolean;
}

export interface MLModelVersion {
  id: number;
  name: string;
  task: string;
  task_label: string;
  model_type: string;
  model_type_label: string;
  version: string;
  metrics: Record<string, number | string>;
  feature_columns: string[];
  training_rows: number;
  test_rows: number;
  dataset_summary: string;
  is_active: boolean;
  trained_by_name: string | null;
  created_at: string;
}

export interface Prediction {
  id: number;
  building: number;
  building_name: string;
  model_version: number | null;
  model_version_label: string | null;
  model_type: string | null;
  horizon: "next_day" | "next_week" | "next_month" | "evaluation";
  target_timestamp: string;
  predicted_kwh: number;
  actual_kwh: number | null;
  lower_bound_kwh: number | null;
  upper_bound_kwh: number | null;
  estimated_cost: number;
  is_synthetic_basis: boolean;
}

export interface Recommendation {
  id: number;
  building: number;
  building_name: string;
  zone_name: string | null;
  equipment_name: string | null;
  category: string;
  title: string;
  problem_detected: string;
  suggested_action: string;
  expected_benefit: string;
  estimated_kwh_savings: number;
  estimated_cost_savings: number;
  tariff_rate_used: number;
  currency: string;
  assumptions: string;
  priority: "low" | "medium" | "high" | "critical";
  difficulty: "easy" | "moderate" | "complex";
  status: "proposed" | "accepted" | "in_progress" | "implemented" | "dismissed";
  is_synthetic_basis: boolean;
  created_at: string;
}

export interface EnergyTariff {
  id: number;
  organization: number;
  organization_name: string;
  name: string;
  currency: string;
  base_rate_per_kwh: string | number;
  peak_rate_per_kwh: string | number | null;
  off_peak_rate_per_kwh: string | number | null;
  peak_start_hour: number;
  peak_end_hour: number;
  demand_charge_per_kw: string | number;
  fixed_monthly_charge: string | number;
  slabs: Array<{ up_to_kwh: number | null; rate: number }>;
  is_default: boolean;
  is_active: boolean;
}

export interface UtilityBill {
  id: number;
  building: number;
  building_name: string;
  tariff: number | null;
  tariff_name: string | null;
  billing_period_start: string;
  billing_period_end: string;
  recorded_kwh: string | number;
  recorded_amount: string | number;
  estimated_amount: string | number;
  variance_amount: number;
  notes: string;
}

export interface MaintenanceRecord {
  id: number;
  task: number | null;
  building: number;
  building_name: string;
  equipment: number | null;
  equipment_name: string | null;
  performed_by_name: string | null;
  service_date: string;
  issue_summary: string;
  action_taken: string;
  cost: string | number;
  notes: string;
}

export interface MaintenanceTask {
  id: number;
  building: number;
  building_name: string;
  equipment: number | null;
  equipment_name: string | null;
  anomaly: number | null;
  anomaly_summary: string | null;
  title: string;
  description: string;
  assigned_to: number | null;
  assigned_to_name: string | null;
  created_by_name: string | null;
  priority: "low" | "medium" | "high" | "critical";
  status: "pending" | "in_progress" | "on_hold" | "completed" | "cancelled";
  due_date: string | null;
  estimated_cost: string | number;
  records: MaintenanceRecord[];
  created_at: string;
}

export interface EnergyReport {
  id: number;
  organization: number;
  organization_name: string;
  building: number | null;
  building_name: string;
  generated_by_name: string | null;
  title: string;
  report_type: string;
  report_type_label: string;
  file_format: "pdf" | "csv" | "xlsx";
  date_start: string | null;
  date_end: string | null;
  summary_data: Record<string, unknown>;
  created_at: string;
}

export interface NotificationItem {
  id: number;
  title: string;
  message: string;
  category: string;
  severity: "info" | "warning" | "high" | "critical";
  is_read: boolean;
  link: string;
  created_at: string;
}

export interface AuditLogItem {
  id: number;
  user_email: string | null;
  user_name: string | null;
  organization_name: string | null;
  action: string;
  entity_type: string;
  entity_id: string;
  details: Record<string, unknown>;
  ip_address: string | null;
  created_at: string;
}

export interface DashboardData {
  kpis: {
    total_kwh: number;
    current_month_kwh: number;
    monthly_target_kwh: number;
    estimated_bill: number;
    total_estimated_cost: number;
    currency: string;
    tariff_rate: number;
    anomalies_total: number;
    anomalies_open: number;
    anomalies_critical: number;
    potential_waste_kwh: number;
    potential_waste_cost: number;
    confirmed_waste_count: number;
    possible_waste_count: number;
    predicted_next_day_kwh: number;
    predicted_next_week_kwh: number;
    efficiency_score: number;
    potential_savings_kwh: number;
    potential_savings_cost: number;
    implemented_savings_kwh: number;
    building_count: number;
    equipment_count: number;
    pending_maintenance_tasks: number;
    reading_count: number;
    contains_synthetic_data: boolean;
  };
  trend: Array<{ date: string; kwh: number; estimated_cost: number; anomalies: number }>;
  building_comparison: Array<{
    id: number;
    name: string;
    building_type: string;
    total_kwh: number;
    monthly_target_kwh: number;
    estimated_cost: number;
    open_anomalies: number;
    intensity_kwh_per_sqm: number;
  }>;
  category_breakdown: Array<{ category: string; kwh: number }>;
  zone_breakdown: Array<{ zone: string; floor: string; kwh: number }>;
  recent_anomalies: Array<{
    id: number;
    building__name: string;
    zone__name: string | null;
    equipment__name: string | null;
    detected_at: string;
    observed_kwh: number;
    baseline_kwh: number;
    severity: string;
    status: string;
    summary: string;
  }>;
}
