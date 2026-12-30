# User Guide

1. **Sign In:** Navigate to `/login` or register a new organization account at `/register`. Local development includes quick-fill buttons for all 5 roles.
2. **Manage Assets:** Add buildings (`Buildings`), organize floors/zones/rooms (`Floors & Zones`), and register appliances (`Equipment`).
3. **Load Data:** Record manual readings under `Readings` or upload CSV/Excel files under `Data Imports`. A sample CSV template is downloadable right inside the page.
4. **Detect Anomalies & Waste:** Run Isolation Forest on `Anomalies`, inspect diagnostic indicators, record analyst reviews (including false positives), and review `Energy Wastage` findings separated into *Confirmed* vs *Possible* waste.
5. **Forecast Consumption:** On `Predictions`, click **Retrain & Forecast** to benchmark LR/RF/GBR on a chronological split and inspect next-day, next-week, and next-month forecasts.
6. **Generate Recommendations & Track Maintenance:** Run `Recommendations` to estimate tariff-priced savings, and convert anomalies into tasks on `Maintenance`.
7. **Analyze Costs & Export Reports:** Manage tariff slabs and utility bill variance under `Cost Analytics`, and generate downloadable PDF/CSV/Excel reports under `Reports`.
