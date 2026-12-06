"""Step 5: write a Harbor-style task folder.

NOTE: this layout (instruction.md, task.toml, environment/Dockerfile, solution/solve.sh,
tests/test.sh writing a reward to /logs/verifier/reward.txt) follows my understanding of
Harbor's task format and has NOT been checked against v0.25.x. If the spec differs, this
is the only file to change.
"""
import json
import shutil
from pathlib import Path

TASK_TOML = """version = "1.0"

[metadata]
author_name = "Mavericks Royal"
difficulty = "easy"
category = "software-engineering"
tags = ["python", "taskforge", "{tag}"]

[verifier]
timeout_sec = 300.0

[agent]
timeout_sec = 900.0

[environment]
build_timeout_sec = 600.0
"""

DOCKERFILE = """FROM python:3.11-slim
WORKDIR /app
COPY repo/ /app/
RUN pip install --no-cache-dir pytest && (pip install --no-cache-dir -e . || true)
"""

TEST_SH = """#!/bin/bash
# Copies the hidden tests into the repo, runs the selected tests, writes reward 1 or 0.
mkdir -p /logs/verifier
cd /app
cp -r /tests/repo/. /app/
if python -m pytest -q -p no:cacheprovider $(cat /tests/test_ids.txt); then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi
"""

SOLVE_SH = """#!/bin/bash
# Reference solution: restore the original source file(s).
cp -r "$(dirname "$0")/files/." /app/
"""

_SKIP = shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache", "*.pyc")


def package_task(task_dir: Path, repo: Path, cand, instruction: str, broken_text: str,
                 original_text: str, f2p: list, p2p: list, test_files: list) -> Path:
    task_dir = Path(task_dir)
    if task_dir.exists():
        shutil.rmtree(task_dir)
    (task_dir / "environment").mkdir(parents=True)
    (task_dir / "solution" / "files").mkdir(parents=True)
    (task_dir / "tests" / "repo").mkdir(parents=True)

    # environment: repo without tests, with the target function broken
    env_repo = task_dir / "environment" / "repo"
    shutil.copytree(repo, env_repo, ignore=_SKIP)
    for rel in test_files:
        f = env_repo / rel
        if f.exists():
            f.unlink()
    (env_repo / cand.file).write_text(broken_text)
    (task_dir / "environment" / "Dockerfile").write_text(DOCKERFILE)

    # tests: hidden test files plus the ids to run
    for rel in test_files:
        dst = task_dir / "tests" / "repo" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(repo / rel, dst)
    (task_dir / "tests" / "test_ids.txt").write_text("\n".join(f2p + p2p) + "\n")
    (task_dir / "tests" / "tests.json").write_text(
        json.dumps({"fail_to_pass": f2p, "pass_to_pass": p2p}, indent=2))
    (task_dir / "tests" / "test.sh").write_text(TEST_SH)

    # solution: the original file
    sol = task_dir / "solution" / "files" / cand.file
    sol.parent.mkdir(parents=True, exist_ok=True)
    sol.write_text(original_text)
    (task_dir / "solution" / "solve.sh").write_text(SOLVE_SH)

    (task_dir / "instruction.md").write_text(instruction)
    (task_dir / "task.toml").write_text(TASK_TOML.format(tag=cand.name))
    for sh in (task_dir / "tests" / "test.sh", task_dir / "solution" / "solve.sh"):
        sh.chmod(0o755)
    return task_dir
