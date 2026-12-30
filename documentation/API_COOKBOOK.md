# WattWise REST API Cookbook

Base URL: `http://127.0.0.1:8000/api/v1` · Swagger UI: `/api/docs/`

## 1. Authenticate (JWT)
```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email":"analyst@wattwise.local","password":"WattWise@123"}'
```

## 2. Dashboard KPIs & Benchmarks
- `GET /api/v1/analytics/dashboard/?building=1`
- `GET /api/v1/analytics/hourly-profile/`
- `GET /api/v1/buildings/benchmarks/`

## 3. Data Quality & Drift
- `GET /api/v1/energy/readings/quality/?building=1`
- `GET /api/v1/predictions/drift/?building=1`

## 4. Trigger ML Pipelines
- `POST /api/v1/anomalies/run/` (`{"contamination": 0.06}`)
- `POST /api/v1/predictions/train/` (`{"building": 1}`)
- `POST /api/v1/recommendations/generate/`

## 5. Generate & Download Reports
- `POST /api/v1/reports/generate/` (`{"report_type":"monthly","file_format":"pdf"}`)
- `GET /api/v1/reports/{id}/download/`
