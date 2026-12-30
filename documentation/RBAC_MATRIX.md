# WattWise — RBAC Permissions Reference

| Capability | Super Admin | Org Admin | Facility Mgr | Energy Analyst | Operator |
|------------|:-----------:|:---------:|:------------:|:--------------:|:--------:|
| `org.delete` / `settings.platform` | Yes | No | No | No | No |
| `org.manage` / `user.manage` / `tariff.manage` | Yes | Yes | No | No | No |
| `building.write` / `equipment.write` | Yes | Yes | Yes | No | No |
| `audit.read` | Yes | Yes | Yes | No | No |
| `energy.import` / `ml.run` / `anomaly.review` | Yes | Yes | Yes | Yes | No |
| `maintenance.write` / `report.export` | Yes | Yes | Yes | Yes* | Yes |

*See `backend/apps/common/rbac_matrix.py` as the authoritative source of truth.
