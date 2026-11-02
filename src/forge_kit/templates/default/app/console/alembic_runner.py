from __future__ import annotations

import subprocess
import sys

from app.console.paths import ROOT


def run_alembic(*args: str) -> int:
    cmd = [sys.executable, "-m", "alembic", *args]
    completed = subprocess.run(cmd, cwd=ROOT, check=False)
    return completed.returncode
