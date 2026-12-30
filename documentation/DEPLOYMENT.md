# Deployment Guide

## Environment Variables
Copy `.env.example` to `.env` and configure:
- `DJANGO_SECRET_KEY`: Strong random secret.
- `DJANGO_DEBUG=False`
- `DJANGO_ALLOWED_HOSTS`: Comma-separated production hostnames.
- `CORS_ALLOWED_ORIGINS`: Allowed frontend origins.
- `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT` (or `DATABASE_URL`).
- `REDIS_URL`: Enables Redis caching and asynchronous Celery workers.

## Docker Compose Deployment
```bash
docker compose up -d --build
```
The frontend Nginx container serves the built Vite SPA on port `5173` (container `80`) and proxies `/api/` to the Gunicorn backend on `8000` with a `25M` upload limit for energy datasets.

## Production Checklist
- Rotate `DJANGO_SECRET_KEY` and database credentials.
- Place TLS termination (e.g., Nginx/Caddy/ALB) in front of the application.
- Disable seeding demo synthetic data in production deployments (`python manage.py migrate` only).
- Back up PostgreSQL and the `ml_artifacts/` / `media/` volumes regularly.
