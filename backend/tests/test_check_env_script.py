import os
import subprocess
import sys
from pathlib import Path


def test_check_env_flags_defaults():
    script = Path(__file__).resolve().parents[2] / "scripts" / "check_env.py"
    env = dict(os.environ)
    env["DJANGO_DEBUG"] = "True"
    env["DJANGO_SECRET_KEY"] = "dev-only"
    res = subprocess.run([sys.executable, str(script)], env=env, capture_output=True, text=True)
    assert res.returncode == 1
    assert "ERROR:" in res.stdout
