# WattWise — Engineering Audit (Phase 1)

**Audit Date:** 2026-12-30  
**Repository:** https://github.com/pernamittasumanthreddy/-WattWise-Smart-Energy-Waste-Detection-Intelligence-System  
**Default Branch:** `main` (commit `bbf5c98`)  
**GitHub Auth:** Authenticated as `pernamittasumanthreddy` (`ADMIN` permission, scopes: `gist, read:org, repo, workflow`).

---

## 1. Current Architecture

- **Backend (`backend/`):** Django 5.2.20, Django REST Framework 3.18.3, SimpleJWT, `django-filter`, `django-cors-headers`, `drf-spectacular`, ReportLab, Matplotlib, openpyxl, Celery (eager locally), PostgreSQL with SQLite dev fallback.
- **ML Engine (`backend/ml_engine/`):** Scikit-learn (`IsolationForest`, `LinearRegression`, `RandomForestRegressor`, `GradientBoostingRegressor`), Pandas, NumPy, Joblib artifact persistence, rule-based waste & recommendation engine, synthetic data generator (`is_synthetic=True`).
- **Frontend (`frontend/`):** React 18, TypeScript, Vite 5, Tailwind CSS, Framer Motion (`reducedMotion="user"`), Recharts, React Hook Form + Zod, Axios with JWT refresh.
- **Infrastructure:** Dockerfiles, `docker-compose.yml` (PostgreSQL 16 + Redis 7 + Gunicorn + Nginx), GitHub Actions CI (`.github/workflows/ci.yml`).

## 2. Existing Features (14 Django Apps + 20 React Routes)

| Domain | Status |
|--------|--------|
| JWT Auth, Register, Password Reset, Login History, 5-Role RBAC | Implemented |
| Multi-Organization Isolation (`OrgScopedQuerySetMixin`) | Implemented |
| Buildings, Floors, Zones, Rooms, Equipment, Smart Meters CRUD | Implemented |
| Manual Readings + CSV/XLSX Import with Dedup & Error Reports | Implemented |
| Isolation Forest Anomaly Detection + Diagnostic Context + Review | Implemented |
| Regression Forecasting (LR / RF / GBR, Chronological 80/20 Split) | Implemented |
| Waste Findings (`confirmed_waste` vs `possible_waste`) | Implemented |
| Data-Driven Recommendation Engine (Tariff-Priced Estimates) | Implemented |
| Tiered Tariff Slabs + Utility Bill Variance | Implemented |
| Dashboard KPIs & Charts (Live Backend Aggregations) | Implemented |
| Maintenance Tasks & Records Linked to Anomalies | Implemented |
| PDF / CSV / Excel Report Exports with Matplotlib Charts | Implemented |
| Notifications Center & Audit Logs | Implemented |

## 3. Baseline Source-Code LOC (via `scripts/count_loc.py`)

Excludes `.git`, `.venv`, `node_modules`, `dist`, `migrations`, `media`, `ml_artifacts`, lockfiles, `db.sqlite3`, and binary assets.

| Category | Files | Code | Comment | Blank | Total |
|----------|------:|-----:|--------:|------:|------:|
| `frontend_production` | 40 | 5,474 | 6 | 342 | 5,822 |
| `backend_production` | 85 | 4,764 | 36 | 665 | 5,465 |
| `ml_and_data` | 12 | 1,149 | 35 | 139 | 1,323 |
| `infrastructure` | 8 | 364 | 17 | 50 | 431 |
| `tests` | 3 | 231 | 1 | 32 | 264 |
| `documentation` | 6 | 141 | 0 | 44 | 185 |
| **TOTAL** | **154** | **12,123** | **95** | **1,272** | **13,490** |

**By Language (Code lines):** Python `6,284`, TypeScript (TSX) `4,676`, TypeScript `655`, Markdown `141`, YAML `86`, JavaScript `74`, JSON `67`, CSS `42`, GitIgnore `34`, Dockerfile `22`, HTML `16`, Nginx `16`, Env Template `6`, INI `4`.

## 4. Existing Git & GitHub Baseline

- **Git Commits (baseline push):** `1` (`bbf5c98` on `main`)
- **Existing PRs before Phase 4:** `0` open, `0` merged, `0` closed (repository was empty prior to initial push)
- **Existing Branches:** `main`

## 5. Existing Tests

- Backend (`pytest`): `9 passed` in `backend/tests/test_wattwise.py`
- Frontend (`vitest`): `5 passed` in `frontend/src/tests/App.test.tsx`
- Live in-process API verification: `19/19` endpoints returned `200 OK`
- Production build: `tsc --noEmit && vite build` passed

## 6. Identified Gaps & Technical Debt

1. **Missing Building Energy Benchmarking & Hourly Profile API:** No EUI (`kWh/m²`) peer-ranking endpoint or 24-hour diurnal load profile analytics endpoint.
2. **Missing Dataset Data-Quality Scoring:** Imports validate rows, but there is no 0–100 data quality score covering completeness, timestamp regularity, duplicate rate, and outlier rate.
3. **Missing ML Model Drift Monitoring:** No statistical drift detector comparing reference training distributions against recent consumption windows (mean shift, std ratio, PSI).
4. **OpenAPI Schema Warnings & Unordered Pagination:** `drf-spectacular` emits schema warnings on `APIView` endpoints and `SerializerMethodField` return types; `FloorViewSet`, `ZoneViewSet`, and `EquipmentViewSet` lack explicit `.order_by(...)` for pagination stability.
5. **Frontend Resilience:** No React `ErrorBoundary`, missing `useDebounce` utility, and minimal component test coverage across dashboard/pages.
6. **Large-Scale Milestones Gap:** Reaching 100,000+ genuine LOC, 100+ genuine commits, and 100+ genuine PRs requires sustained multi-sprint engineering. Artificial padding is strictly excluded.

## 7. Security & Performance Notes

- **Security:** `ALLOWED_HOSTS` restricts hosts; JWT rotation + blacklisting enabled; `OrgScopedQuerySetMixin` enforces tenant isolation; uploads capped at 20 MB with extension checks; `super_admin` escalation blocked in public registration. *To improve:* add automated secrets/security regression tests and tighten DRF schema hints.
- **Performance:** Time-series composite indexes exist on `EnergyReading` and `AnomalyDetection`. *To improve:* add explicit pagination ordering, frontend code-splitting/lazy routes, and pre-aggregated hourly benchmarking queries.

## 8. Immediate Expansion Roadmap (Honest PR Sequence)

1. PR #1: `feature/engineering-audit-and-tracking` — `scripts/count_loc.py`, PR template, audit & progress docs.
2. PR #2: `feature/building-energy-benchmarking` — EUI benchmarking service, hourly load profile analytics API, and known-value tests.
3. PR #3: `feature/data-quality-scoring` — Energy dataset quality scorer (`0–100`), API endpoint, and unit tests.
4. PR #4: `feature/ml-drift-monitoring` — Statistical drift detector (PSI, mean-shift, variance ratio), API endpoint, and tests.
5. PR #5: `feature/openapi-pagination-and-security-tests` — Fix pagination ordering warnings, OpenAPI type hints, and add security/RBAC/isolation regression tests.
6. PR #6: `feature/frontend-error-boundary-and-tests` — React `ErrorBoundary`, `useDebounce` hook, and expanded Vitest test coverage.
