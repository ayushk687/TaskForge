"""Orchestrates: mine -> break -> select tests -> write -> package -> validate."""
import json
import shutil
import tempfile
from pathlib import Path

from .breaker import break_source
from .miner import find_candidates, is_test_file
from .packager import package_task
from .runner import run_pytest
from .validator import validate_task
from .writer import leaks_solution, write_instruction

_SKIP = shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache", "*.pyc")


def generate(repo, src, out, max_tasks=5, use_llm=False, log=print) -> dict:
    repo, out = Path(repo).resolve(), Path(out)
    tasks_dir, logs_dir = out / "tasks", out / "validation_logs"
    tasks_dir.mkdir(parents=True, exist_ok=True)
    logs_dir.mkdir(parents=True, exist_ok=True)

    test_files = sorted(p.relative_to(repo).as_posix() for p in repo.rglob("*.py")
                        if is_test_file(p.relative_to(repo)) and ".git" not in p.parts)
    base, _ = run_pytest(repo)
    passing = {k for k, v in base.items() if v == "PASSED"}
    log(f"baseline: {len(passing)} passing tests")

    report = {"repo": str(repo), "candidates": 0, "built": 0, "valid": 0, "rejected": []}
    cands = find_candidates(repo, src)
    report["candidates"] = len(cands)
    log(f"mined {len(cands)} candidate functions")

    for cand in cands:
        if report["valid"] >= max_tasks:
            break
        original = (repo / cand.file).read_text()
        broken = break_source(original, cand)
        with tempfile.TemporaryDirectory() as tmp:
            w = Path(tmp) / "r"
            shutil.copytree(repo, w, ignore=_SKIP)
            (w / cand.file).write_text(broken)
            after, _ = run_pytest(w)
        f2p = sorted(t for t in passing if after.get(t) != "PASSED")
        p2p = sorted(t for t in passing if after.get(t) == "PASSED")
        if not f2p:
            report["rejected"].append({"function": cand.name, "reason": "no test exercises it"})
            log(f"  skip {cand.name}: no test exercises it")
            continue
        instruction = write_instruction(cand, use_llm)
        if leaks_solution(instruction, cand):
            report["rejected"].append({"function": cand.name, "reason": "instruction leaks solution"})
            log(f"  skip {cand.name}: instruction leaks solution")
            continue
        name = f"{repo.name}-{cand.name}"
        tdir = package_task(tasks_dir / name, repo, cand, instruction, broken, original,
                            f2p, p2p, test_files)
        report["built"] += 1
        res = validate_task(tdir)
        (logs_dir / f"{name}.json").write_text(json.dumps(res, indent=2))
        if res["valid"]:
            report["valid"] += 1
            log(f"  OK   {name}: {len(f2p)} fail-to-pass, {len(p2p)} pass-to-pass")
        else:
            shutil.rmtree(tdir)
            report["rejected"].append({"function": cand.name, "reason": "failed validation"})
            log(f"  FAIL {name}: failed validation, discarded")
    (out / "report.json").write_text(json.dumps(report, indent=2))
    return report
