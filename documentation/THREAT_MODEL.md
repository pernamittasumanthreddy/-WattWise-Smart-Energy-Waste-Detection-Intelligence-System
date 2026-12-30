# WattWise — Security Threat Model

| Threat / Vector | Mitigation Implemented | Residual Follow-up |
|-----------------|------------------------|--------------------|
| Brute-force login | DRF `ScopedRateThrottle` (`auth`: 20/min), `LoginHistory` tracking, `assess_login_risk()` | Account lockout cooldown policy |
| Privilege escalation | Public registration coerces `super_admin` down; admin actions enforce `ADMIN_ROLES` | Automated pen-test suite |
| Cross-tenant data leak | `OrgScopedQuerySetMixin` scopes every queryset to membership org IDs | Postgres Row-Level Security (optional) |
| Malicious file upload | 20 MB size cap, extension allowlist, `sanitize_filename()`, strict pandas parsing | ClamAV scanning in prod if required |
| CSV formula injection | `sanitize_cell()` escapes leading `= + - @` chars on audit exports | Apply across all CSV report exports |
| Secret leakage | `.env` gitignored, `mask_secret()` & `short_fingerprint()`, `validate_security_config()` | CI secrets scanning action |
