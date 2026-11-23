"""Launch the repository procedure from any working directory."""

import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[3]
command = [sys.executable, "scripts/local_check.py", *sys.argv[1:]]
raise SystemExit(subprocess.call(command, cwd=root))
