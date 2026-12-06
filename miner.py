"""Step 1: mine candidate functions from a repo with the ast module."""
import ast
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Candidate:
    file: str          # path relative to repo root, posix style
    name: str
    signature: str
    docstring: str
    body_start: int    # 1-based line of first statement after the docstring
    end_lineno: int
    source: str        # full original function source (never shown to the agent)


def is_test_file(rel: Path) -> bool:
    return "tests" in rel.parts or rel.name.startswith("test_") or rel.name == "conftest.py"


def find_candidates(repo: Path, src: str, min_lines: int = 3) -> list[Candidate]:
    repo = Path(repo)
    out: list[Candidate] = []
    for p in sorted((repo / src).rglob("*.py")):
        rel = p.relative_to(repo)
        if is_test_file(rel) or p.name == "__init__.py":
            continue
        text = p.read_text()
        lines = text.splitlines()
        for node in ast.parse(text).body:
            if not isinstance(node, ast.FunctionDef) or node.name.startswith("_"):
                continue
            doc = ast.get_docstring(node)
            rest = node.body[1:]
            if not doc or not rest:
                continue
            if node.end_lineno - rest[0].lineno + 1 < min_lines:
                continue
            ret = f" -> {ast.unparse(node.returns)}" if node.returns else ""
            out.append(Candidate(
                file=rel.as_posix(), name=node.name,
                signature=f"{node.name}({ast.unparse(node.args)}){ret}",
                docstring=doc, body_start=rest[0].lineno, end_lineno=node.end_lineno,
                source="\n".join(lines[node.lineno - 1:node.end_lineno]),
            ))
    return out
