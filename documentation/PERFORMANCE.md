# WattWise — Performance Tuning Guide

- **Indexes:** Composite indexes on `EnergyReading` `(building, timestamp)`, `(building, zone, timestamp)`, and `(equipment, timestamp)` accelerate dashboard aggregations.
- **Pagination:** Default page size is `25`, max `200` via `StandardResultsSetPagination`.
- **Caching:** Configure `REDIS_URL` to switch from `LocMemCache` to shared Redis caching using `build_org_cache_key()`.
- **Async ML Jobs:** Set `CELERY_TASK_ALWAYS_EAGER=False` with a running Redis broker + Celery worker for large retraining jobs.
- **Gunicorn Workers:** Start with `2 * CPU + 1` workers behind Nginx.
