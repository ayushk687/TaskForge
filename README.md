# TaskForge

Turns a Python repository into validated, containerized coding tasks for benchmarking AI coding agents.

**Team:** Mavericks Royal · **Team leader:** Ayush Kakulte

## Problem
Hand-written coding benchmarks are slow to build, easy to leak into training data, and hard to reproduce. TaskForge generates tasks on demand from real repository code and keeps only the ones it can prove are solvable.

## How it works
```
repo @ baseline commit
  -> mine candidate functions (ast)
  -> break the target (replace body with NotImplementedError); keep the original as the reference
  -> select tests empirically: fail-to-pass and pass-to-pass, from the repo's own suite
  -> write the instruction (template, or Claude with --llm); reject it if it leaks body lines
  -> package a Harbor-style task folder
  -> validate: baseline must fail the target tests, reference must pass everything
  -> keep valid tasks, discard the rest, write a report
```
Tests come from the repo's existing suite, not from a model, so a task is only built when a real test exercises the function. The mined function with no test is rejected rather than turned into an unsolvable task.

## Quick start
```
pip install -e ".[dev]"
taskforge generate --repo examples/sample_repo --src textkit --out out
taskforge validate out/tasks/sample_repo-slugify
pytest tests
```
For a real repo (for example pallets/click), pin a commit first:
```
git clone https://github.com/pallets/click && cd click && git checkout <commit> && cd ..
taskforge generate --repo click --src src/click --out out --max-tasks 10
```

## Task layout
```
<task>/
  instruction.md
  task.toml
  environment/Dockerfile, environment/repo/    # repo with the target function broken, tests removed
  tests/test.sh, test_ids.txt, tests.json, repo/   # hidden tests; test.sh writes a reward
  solution/solve.sh, solution/files/           # the original source
```

## Honest status
- **Harbor layout is unverified.** `src/taskforge/packager.py` follows my understanding of Harbor's task format and has not been checked against v0.25.x. If the spec differs, that is the only file to change. Run Harbor's own validation on a generated task before relying on it.
- **Validation runs locally with pytest**, in a temp copy, not inside Docker. The Dockerfile and `test.sh` are generated but not built or run here.
- **Not run on pallets/click.** It was developed against `examples/sample_repo`, a small package included so the pipeline runs offline. Click's own suite may need extra test dependencies.
- **`--llm` is untested.** It sends only the signature and docstring to Claude (never the body) and falls back to the template on any error. Model name is set by `TASKFORGE_MODEL`.
- **Not built:** running an agent against the tasks and scoring it. The report counts mined, built, valid and rejected tasks only.
- Only top-level public functions with docstrings are mined. Methods, bug-fix tasks and commit mining are future work.
- `samples/tasks/` holds three generated tasks. Validation logs are not included: run `taskforge generate` to produce them.

## License
MIT
