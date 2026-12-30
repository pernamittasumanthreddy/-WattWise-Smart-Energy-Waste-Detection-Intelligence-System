#!/usr/bin/env python3
"""Standalone pre-flight environment checker for WattWise deployments."""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from apps.common.security_checks import validate_security_config  # noqa: E402


def main() -> int:
    secret = os.environ.get("DJANGO_SECRET_KEY", "")
    debug = os.environ.get("DJANGO_DEBUG", "True").lower() in ("true", "1", "yes")
    hosts = [h.strip() for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",") if h.strip()]
    cors = [c.strip() for c in os.environ.get("CORS_ALLOWED_ORIGINS", "").split(",") if c.strip()]
    res = validate_security_config(secret, debug, hosts, cors)
    if res["passed"]:
        print("OK: environment passed production security checks.")
        return 0
    for issue in res["issues"]:
        print(f"ERROR: {issue}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
