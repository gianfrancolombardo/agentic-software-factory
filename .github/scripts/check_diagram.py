"""Fail if the Mermaid diagram in docs/state-machine.md differs from `metrics_report.py machine`."""
import subprocess
import sys

out = subprocess.run(
    [sys.executable, "skills/measure-flow/metrics_report.py", "machine"],
    check=True, capture_output=True, text=True,
).stdout.strip()
doc = open("docs/state-machine.md", encoding="utf-8").read()
if out not in doc:
    sys.exit("docs/state-machine.md is out of sync with metrics_report.py machine")
print("diagram in sync")
