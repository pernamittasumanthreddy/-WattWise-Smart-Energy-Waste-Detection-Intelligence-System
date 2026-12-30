# WattWise — CSV & Excel Import Specification

- **Accepted formats:** `.csv`, `.xlsx`, `.xls` (max 20 MB).
- **Required columns:** `timestamp` (UTC/ISO/common date strings), `kwh` (`0` to `1,000,000`).
- **Optional columns:** `building`, `floor`, `zone`, `equipment`, `voltage`, `current`, `power_kw`, `power_factor` (`0–1`), `temperature_c`, `operating_state` (`running`, `idle`, `off`).
- **Aliases:** `datetime`/`reading_time` -> `timestamp`; `consumption_kwh`/`energy_kwh` -> `kwh`.
- **Duplicate handling:** Identical `(building, zone, equipment, timestamp)` entries are skipped and counted in `duplicate_rows`.
