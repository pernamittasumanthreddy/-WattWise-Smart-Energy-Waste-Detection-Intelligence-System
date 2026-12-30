# WattWise — Backup & Recovery Runbook

## PostgreSQL Backup (Docker)
```bash
docker compose exec db pg_dump -U wattwise wattwise > backup_$(date +%F).sql
```

## Checksum Verification
Use `scripts/backup_manifest.py` (`file_checksum_entry`) to generate SHA-256 checksums before moving backups to encrypted off-site storage.

## Restore Drill
1. Create a fresh PostgreSQL database.
2. Restore SQL dump via `psql -U wattwise wattwise < backup.sql`.
3. Restore `backend/media/` (uploads/reports) and `backend/ml_artifacts/` (Joblib models).
4. Verify `/api/health/` and run `python manage.py check`.
