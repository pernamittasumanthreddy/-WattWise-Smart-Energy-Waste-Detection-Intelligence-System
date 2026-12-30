# WattWise — Quality Gates & Parameter Validation Matrix

Execution Date: **2026-12-30**

| # | Parameter | Expected Result | Actual Result | Status | Test Reference |
|---|-----------|-----------------|---------------|--------|----------------|
| 1 | Frontend starts / builds cleanly | `tsc --noEmit && vite build` exit 0 | Exited 0, local assets bundled | PASS | `npm run build` |
| 2 | Backend starts & serves health | `GET /api/health/` returns 200 | Returned 200 `{"status":"ok"}` | PASS | In-process APIClient probe |
| 3 | Database connection & migrations | All migrations apply cleanly | 14 apps migrated OK (SQLite fallback) | PASS | `manage.py migrate` |
| 4 | Authentication (JWT) | Login returns access/refresh & `/me/` works | Returned 200 with JWT & user role | PASS | `test_auth_login_and_me` |
| 5 | Role-based permissions | Operator blocked from building create & CSV upload | Returned 403 on both | PASS | `test_operator_cannot_create_building_or_upload_csv` |
| 6 | Organization data isolation | Org A cannot view Org B buildings | Isolated cleanly | PASS | `test_organization_data_isolation` |
| 7 | CSV import validation & dedup | Valid imported, dupes skipped, errors reported | 2 imported, 1 dup, 2 failed | PASS | `test_csv_import_validation_and_duplicate_detection` |
| 8 | Excel import support | `.xlsx` parsed via `openpyxl` | Code wired; dedicated unit test pending | PARTIAL | `apps/energy/importers.py` |
| 9 | Isolation Forest anomaly detection | Flags outliers + diagnostic indicators | Executed on synthetic df, flagged >0 | PASS | `test_isolation_forest_and_regression_models` |
| 10 | Regression models & metrics | LR, RF, GBR trained with MAE/RMSE/R² | All 3 trained on time split | PASS | `test_isolation_forest_and_regression_models` |
| 11 | Tariff slab calculation | 250 kWh (100@0.10 + 150@0.20 + 50 fixed) = 90 | Exact match `90.0` | PASS | `test_tariff_slab_calculation` |
| 12 | Recommendations calculation | Generates records from over-consumption | Created >= 1 recommendation | PASS | `test_recommendations_and_report_exports` |
| 13 | Report exports (PDF/CSV/XLSX) | Generates & downloads non-empty files | All 3 formats returned 200 & bytes > 50 | PASS | `test_recommendations_and_report_exports` |
| 14 | Anomaly review & feedback | Status updated + `feedback_for_retraining=True` | Exact match | PASS | `test_anomaly_review_workflow` |
| 15 | All seeded API routes | 200 OK across 19 core routes + OpenAPI schema | 19/19 returned 200 OK | PASS | APIClient probe |
| 16 | Frontend unit tests | Vitest + RTL pass with zero ref warnings | 5/5 passed, 0 ref warnings | PASS | `src/tests/App.test.tsx` |
| 17 | Docker startup & Compose | Containers build & start PostgreSQL/Redis | Not executed in sandbox | NOT RUN | `docker-compose.yml` |
| 18 | Playwright E2E suite | Full browser flows | Not yet added/run | NOT RUN | Roadmap |
| 19 | Python runtime syntax checks | `ruff --select E9,F63,F7,F82` clean | `All checks passed!` | PASS | Ruff CLI |
