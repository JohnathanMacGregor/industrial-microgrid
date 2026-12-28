"""Run both cases and rebuild the tables and figures with the same Python interpreter."""
from pathlib import Path
from subprocess import run
import sys

root = Path(__file__).resolve().parent
for script in ("compare.py", "chart.py"):
    run([sys.executable, str(root / script)], cwd=root, check=True)
print("Results saved in", root / "results")
