# WattWise — Test Results Log

## 2026-12-30 — Initial Baseline Verification

- **Backend `pytest`:** `9 passed in 105.57s` (exit code 0).
- **Frontend `vitest`:** `5 passed in 22.90s` (exit code 0, zero React ref warnings).
- **Frontend production build:** `tsc --noEmit && vite build` passed (exit code 0).
- **Backend runtime lint (`ruff --select E9,F63,F7,F82`):** `All checks passed!`.
- **Seeded API Probe:** `19/19` endpoints returned `200 OK` against seeded `db.sqlite3`.
- **Not run in sandbox:** Docker Compose runtime & Playwright browser E2E.
