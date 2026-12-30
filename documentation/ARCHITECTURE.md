# WattWise Architecture

WattWise uses a clean monorepo split between a Django REST Framework backend (with a dedicated `ml_engine` package) and a React/TypeScript/Vite frontend.

## Layers

1. **Frontend (`frontend/`)** — React 18, TypeScript, Tailwind CSS, Framer Motion, Recharts, React Hook Form + Zod, Axios with silent JWT token refresh.
2. **REST API (`backend/config/` & `backend/apps/`)** — Versioned under `/api/v1/` with OpenAPI 3 documentation via `drf-spectacular` at `/api/docs/`.
3. **Tenant Isolation & RBAC (`apps/common/permissions.py`)** — `OrgScopedQuerySetMixin` restricts querysets to the authenticated user's organization memberships (except `super_admin`). Role permissions govern writes, dataset imports, ML runs, user management, and audit logs.
4. **ML Engine (`backend/ml_engine/`)** — Preprocessing, feature engineering, Isolation Forest anomaly detection, time-split regression forecasting, waste rule evaluation, Joblib model registry, recommendation engine, and synthetic data generator.
5. **Storage** — PostgreSQL in production/Docker (with SQLite local fallback), Redis/Celery optional async broker (eager mode locally when Redis is unset), local media storage for dataset uploads, generated reports, and Joblib artifacts.
