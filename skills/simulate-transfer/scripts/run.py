"""Launch the localhost simulation from any working directory."""

import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[3]
command = [sys.executable, "-m", "scripts.simulate_transfer", *sys.argv[1:]]
raise SystemExit(subprocess.call(command, cwd=root))
