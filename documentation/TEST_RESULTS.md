# WattWise — Test Results Log

## 2026-12-30 — Post-PR #6 Full Verification (`main` `1404380`)

- **Backend `pytest` (full suite):** `16 passed in 57.82s` (exit code 0, zero warnings).
  - `test_wattwise.py` (9 tests): tariffs, JWT auth, org isolation, RBAC 403s, CSV validation/dedup, preprocessing & time split, Isolation Forest, LR/RF/GBR comparison, recommendations, PDF/CSV/XLSX exports, anomaly review feedback.
  - `test_benchmarking.py` (1 test): known-value EUI calculation, peer ranking, percentile, API endpoint.
  - `test_data_quality_and_xlsx.py` (1 test): known-value quality score/grade degradation + `.xlsx` Excel import end-to-end.
  - `test_ml_drift.py` (2 tests): adaptive-bin PSI stable vs shifted drift + API endpoint.
  - `test_security_rbac.py` (3 tests): unauthenticated 401s, `super_admin` escalation block, audit restriction 403, cross-org 404, invalid file extension 400.
- **Frontend `vitest`:** `2 test files passed, 8 tests passed in 8.85s` (`App.test.tsx`, `ErrorBoundary.test.tsx`).
- **Frontend production build:** `tsc --noEmit && vite build` passed (exit code 0).
- **LOC Audit (`scripts/count_loc.py`):** `173 files, 12,873 code LOC, 14,382 total lines`.
- **Not run in sandbox:** Docker Compose runtime startup & Playwright browser E2E.
