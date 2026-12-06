"""Step 3: remove the target implementation. The original file becomes the reference solution."""
from .miner import Candidate


def break_source(text: str, cand: Candidate) -> str:
    lines = text.splitlines(keepends=True)
    first = lines[cand.body_start - 1]
    indent = first[: len(first) - len(first.lstrip())]
    stub = f'{indent}raise NotImplementedError("TODO: implement {cand.name}")\n'
    return "".join(lines[: cand.body_start - 1] + [stub] + lines[cand.end_lineno:])
