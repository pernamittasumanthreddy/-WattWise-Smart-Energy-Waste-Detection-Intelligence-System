# Database Schema

Core normalized models across 14 Django apps:

- **accounts:** `User`, `LoginHistory`, `PasswordResetRequest`
- **organizations:** `Organization`, `OrganizationMembership`
- **buildings:** `Building`, `Floor`, `Zone`, `Room`
- **equipment:** `Equipment`, `EnergyMeter`
- **tariffs:** `EnergyTariff` (supports flat and tiered slab JSON), `UtilityBill`
- **energy:** `EnergyReading` (composite time-series indexes on `(building, timestamp)`, `(building, zone, timestamp)`, `(equipment, timestamp)`), `DatasetImport`
- **anomalies:** `AnomalyDetection`, `AnomalyReview`, `WasteFinding`
- **predictions:** `MLModelVersion`, `Prediction`
- **recommendations:** `Recommendation`
- **maintenance:** `MaintenanceTask`, `MaintenanceRecord`
- **reports:** `EnergyReport`
- **notifications:** `Notification`
- **audit:** `AuditLog`

Every entity includes `created_at` / `updated_at` timestamps via `TimeStampedModel`. Organization isolation is enforced on all list, detail, create, and update endpoints.
