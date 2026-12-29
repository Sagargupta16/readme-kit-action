# /// script
# requires-python = ">=3.12,<3.15"
# dependencies = ["pytest==9.1.1", "pyyaml==6.0.3", "ruff==0.17.1"]
#
# [tool.uv]
# no-build = true # wheels only: no package code runs at install
# ///
"""Run every code check of CI in one command: ruff, then pytest.

    uv run scripts/check.py

The pins above are bumped by hand: Renovate reads a script header only when its config
names the file, and a ruff release that grows the default ruleset can turn an unchanged
tree red. PyYAML is the pin of action.yml, so the tests run against what consumers get;
that version has no wheel for Python 3.15.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STEPS = {"ruff": ["ruff", "check", "."], "pytest": ["pytest", "-v"]}


def main() -> int:
    failed = [
        name
        for name, command in STEPS.items()
        if subprocess.run([sys.executable, "-m", *command], cwd=ROOT, check=False).returncode
    ]
    print(f"check: FAILED: {', '.join(failed)}" if failed else "check: all passed")
    return bool(failed)


if __name__ == "__main__":
    sys.exit(main())
