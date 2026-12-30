"""Production configuration security readiness validator."""
from __future__ import annotations


def validate_security_config(
    secret_key: str,
    debug: bool,
    allowed_hosts: list[str],
    cors_origins: list[str] | None = None,
) -> dict:
    warnings: list[str] = []
    if debug:
        warnings.append("DJANGO_DEBUG is True; disable in production.")
    if not secret_key or len(secret_key) < 32 or "dev-only" in secret_key or "change-me" in secret_key:
        warnings.append("DJANGO_SECRET_KEY is weak or uses a development default.")
    if "*" in allowed_hosts:
        warnings.append("ALLOWED_HOSTS contains wildcard '*'.")
    if cors_origins and "*" in cors_origins:
        warnings.append("CORS_ALLOWED_ORIGINS contains wildcard '*'.")
    return {"passed": len(warnings) == 0, "issue_count": len(warnings), "issues": warnings}
