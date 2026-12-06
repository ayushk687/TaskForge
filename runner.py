"""Run pytest in a directory and parse per-test outcomes."""
import re
import subprocess
import sys

_LINE = re.compile(r"^(PASSED|FAILED|ERROR)\s+(\S+)")


def run_pytest(cwd, ids=None, timeout=300):
    cmd = [sys.executable, "-m", "pytest", "-q", "-rA", "-p", "no:cacheprovider",
           "--no-header", *(ids or [])]
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    results = {}
    for line in r.stdout.splitlines():
        m = _LINE.match(line)
        if m:
            results[m.group(2)] = m.group(1)
    return results, r.stdout + r.stderr
