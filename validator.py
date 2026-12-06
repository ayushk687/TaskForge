"""Step 6: the gate. Baseline must fail the target tests; the reference must pass everything."""
import json
import shutil
import tempfile
from pathlib import Path

from .runner import run_pytest

_SKIP = shutil.ignore_patterns("__pycache__", ".pytest_cache", "*.pyc")


def validate_task(task_dir) -> dict:
    task_dir = Path(task_dir)
    spec = json.loads((task_dir / "tests" / "tests.json").read_text())
    f2p, p2p = spec["fail_to_pass"], spec["pass_to_pass"]
    ids = f2p + p2p
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "app"
        shutil.copytree(task_dir / "environment" / "repo", work, ignore=_SKIP)
        shutil.copytree(task_dir / "tests" / "repo", work, dirs_exist_ok=True)
        before, out_before = run_pytest(work, ids)

        shutil.copytree(task_dir / "solution" / "files", work, dirs_exist_ok=True)
        after, out_after = run_pytest(work, ids)

    baseline_fails = all(before.get(t) != "PASSED" for t in f2p)
    pass_keeps = all(before.get(t) == "PASSED" for t in p2p)
    reference_passes = all(after.get(t) == "PASSED" for t in ids)
    return {
        "task": task_dir.name,
        "fail_to_pass": f2p, "pass_to_pass": p2p,
        "baseline_fails_target_tests": baseline_fails,
        "baseline_keeps_existing_tests": pass_keeps,
        "reference_passes_all": reference_passes,
        "valid": baseline_fails and pass_keeps and reference_passes,
        "log_baseline": out_before[-1500:], "log_reference": out_after[-1500:],
    }
