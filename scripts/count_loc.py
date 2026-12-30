#!/usr/bin/env python3
"""Accurate source-code LOC counter for WattWise.

Excludes dependencies, virtual environments, build outputs, lockfiles,
binary assets, media/artifacts, and duplicate paths. Reports blank,
comment, and code lines separately by language and project category,
plus writes a machine-readable JSON report.
"""
from __future__ import annotations

import argparse
import json
import os
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

EXCLUDE_DIRS = {
    ".git",
    ".venv",
    "venv",
    "env",
    "node_modules",
    "dist",
    "build",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    "staticfiles",
    "media",
    "ml_artifacts",
    "coverage",
    "htmlcov",
    ".vite",
    "migrations",
}

EXCLUDE_FILES = {
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "poetry.lock",
    "db.sqlite3",
    "loc_report.json",
}

EXT_TO_LANG = {
    ".py": "Python",
    ".ts": "TypeScript",
    ".tsx": "TypeScript (TSX)",
    ".js": "JavaScript",
    ".jsx": "JavaScript (JSX)",
    ".css": "CSS",
    ".html": "HTML",
    ".json": "JSON",
    ".yml": "YAML",
    ".yaml": "YAML",
    ".md": "Markdown",
    ".sql": "SQL",
    ".sh": "Shell",
    ".ps1": "PowerShell",
    ".ini": "INI",
    ".toml": "TOML",
    ".conf": "Nginx/Conf",
    ".env.example": "Env Template",
}

FILENAME_LANG = {
    "Dockerfile": "Dockerfile",
    ".gitignore": "GitIgnore",
    ".env.example": "Env Template",
}

COMMENT_PREFIXES = {
    "Python": ("#",),
    "Shell": ("#",),
    "PowerShell": ("#",),
    "YAML": ("#",),
    "Dockerfile": ("#",),
    "Nginx/Conf": ("#",),
    "INI": ("#", ";"),
    "TOML": ("#",),
    "Env Template": ("#",),
    "GitIgnore": ("#",),
    "TypeScript": ("//", "/*", "*", "*/"),
    "TypeScript (TSX)": ("//", "/*", "*", "*/"),
    "JavaScript": ("//", "/*", "*", "*/"),
    "JavaScript (JSX)": ("//", "/*", "*", "*/"),
    "CSS": ("/*", "*", "*/"),
    "SQL": ("--", "/*", "*"),
}


def categorize(rel_path: str) -> str:
    p = rel_path.replace("\\", "/")
    if p.startswith("documentation/") or p.endswith(".md"):
        return "documentation"
    if "/tests/" in p or p.startswith("tests/") or p.endswith(".test.tsx") or p.endswith(".test.ts") or "/test_" in p:
        return "tests"
    if p.startswith("backend/ml_engine/"):
        return "ml_and_data"
    if p.startswith("datasets/"):
        return "datasets_sample"
    if (
        p.startswith(".github/")
        or p.startswith("scripts/")
        or p.startswith("infrastructure/")
        or p.endswith("Dockerfile")
        or p.endswith("docker-compose.yml")
        or p.endswith("nginx.conf")
        or p == ".gitignore"
        or p == ".env.example"
    ):
        return "infrastructure"
    if p.startswith("frontend/"):
        return "frontend_production"
    if p.startswith("backend/"):
        return "backend_production"
    return "other"


def is_binary(path: Path) -> bool:
    try:
        chunk = path.read_bytes()[:2048]
        return b"\x00" in chunk
    except Exception:
        return True


def count_file(path: Path, lang: str) -> tuple[int, int, int]:
    blank = 0
    comment = 0
    code = 0
    prefixes = COMMENT_PREFIXES.get(lang, ())
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return 0, 0, 0
    for raw in text.splitlines():
        s = raw.strip()
        if not s:
            blank += 1
        elif prefixes and s.startswith(prefixes):
            comment += 1
        else:
            code += 1
    return code, comment, blank


def main() -> int:
    parser = argparse.ArgumentParser(description="Count WattWise source-code LOC accurately.")
    parser.add_argument("--root", default=".", help="Repository root path")
    parser.add_argument("--json-out", default="reports/loc_report.json", help="Output JSON report path")
    parser.add_argument("--include-datasets", action="store_true", help="Include datasets/ directory")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    seen: set[Path] = set()
    by_lang = defaultdict(lambda: {"files": 0, "code": 0, "comment": 0, "blank": 0, "total": 0})
    by_cat = defaultdict(lambda: {"files": 0, "code": 0, "comment": 0, "blank": 0, "total": 0})
    totals = {"files": 0, "code": 0, "comment": 0, "blank": 0, "total": 0}

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDE_DIRS)
        rel_dir = Path(dirpath).relative_to(root)
        if not args.include_datasets and rel_dir.parts and rel_dir.parts[0] == "datasets":
            dirnames[:] = []
            continue
        for fname in sorted(filenames):
            path = Path(dirpath) / fname
            real = path.resolve()
            if real in seen:
                continue
            rel = path.relative_to(root)
            if path.name in EXCLUDE_FILES or path.name.endswith(".min.js") or path.name.endswith(".min.css"):
                continue

            lang = FILENAME_LANG.get(path.name) or EXT_TO_LANG.get(path.suffix.lower())
            if not lang:
                continue
            if is_binary(path):
                continue

            seen.add(real)
            code, comment, blank = count_file(path, lang)
            total = code + comment + blank
            cat = categorize(str(rel))

            for bucket in (by_lang[lang], by_cat[cat], totals):
                bucket["files"] += 1
                bucket["code"] += code
                bucket["comment"] += comment
                bucket["blank"] += blank
                bucket["total"] += total

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "root": str(root),
        "exclusions": {
            "directories": sorted(EXCLUDE_DIRS),
            "files": sorted(EXCLUDE_FILES),
            "datasets_included": args.include_datasets,
        },
        "totals": totals,
        "by_category": dict(sorted(by_cat.items())),
        "by_language": dict(sorted(by_lang.items(), key=lambda kv: kv[1]["code"], reverse=True)),
    }

    out_path = root / args.json_out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"WattWise LOC Report ({report['generated_at']})")
    print("=" * 64)
    print(f"{'Category':<24} {'Files':>6} {'Code':>8} {'Comment':>8} {'Blank':>7} {'Total':>8}")
    print("-" * 64)
    for k, v in report["by_category"].items():
        print(f"{k:<24} {v['files']:>6} {v['code']:>8} {v['comment']:>8} {v['blank']:>7} {v['total']:>8}")
    print("-" * 64)
    print(f"{'TOTAL':<24} {totals['files']:>6} {totals['code']:>8} {totals['comment']:>8} {totals['blank']:>7} {totals['total']:>8}")
    print(f"\nSaved JSON report: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
