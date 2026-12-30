"""Declarative RBAC capability matrix for WattWise's 5 roles."""
from __future__ import annotations

ROLE_CAPABILITIES: dict[str, frozenset[str]] = {
    "super_admin": frozenset({
        "org.manage", "org.delete", "user.manage", "tariff.manage", "building.write",
        "equipment.write", "energy.import", "ml.run", "anomaly.review", "maintenance.write",
        "report.export", "audit.read", "settings.platform",
    }),
    "org_admin": frozenset({
        "org.manage", "user.manage", "tariff.manage", "building.write", "equipment.write",
        "energy.import", "ml.run", "anomaly.review", "maintenance.write", "report.export", "audit.read",
    }),
    "facility_manager": frozenset({
        "building.write", "equipment.write", "energy.import", "ml.run", "anomaly.review",
        "maintenance.write", "report.export", "audit.read",
    }),
    "energy_analyst": frozenset({
        "energy.import", "ml.run", "anomaly.review", "report.export",
    }),
    "building_operator": frozenset({
        "maintenance.write", "report.export",
    }),
}


def capabilities_for_role(role: str | None) -> list[str]:
    if not role:
        return []
    return sorted(ROLE_CAPABILITIES.get(role, frozenset()))


def role_can(role: str | None, capability: str) -> bool:
    if not role:
        return False
    return capability in ROLE_CAPABILITIES.get(role, frozenset())
