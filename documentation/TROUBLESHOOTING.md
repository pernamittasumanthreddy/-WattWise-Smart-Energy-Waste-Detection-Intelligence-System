# WattWise — Troubleshooting Guide

- **`DisallowedHost` on API tests:** Pass `HTTP_HOST="localhost"` or configure `DJANGO_ALLOWED_HOSTS`.
- **CORS blocked in browser:** Verify `CORS_ALLOWED_ORIGINS` includes your frontend URL (e.g. `http://localhost:5173`).
- **PostgreSQL unavailable locally:** Unset `DATABASE_URL` and `POSTGRES_DB` to use the built-in SQLite fallback.
- **CSV import rejects rows:** Check required headers (`timestamp`, `kwh`) via `GET /api/v1/energy/readings/sample_template/`.
- **ML forecasting falls back to mean:** Ensure the building has at least 20 hourly energy readings before training.
