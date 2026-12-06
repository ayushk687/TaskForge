"""Step 2: write the task instruction. No solution code may appear in it."""
import os
from .miner import Candidate

TEMPLATE = """# Implement `{name}`

The function `{signature}` in `{file}` currently raises `NotImplementedError`.
Implement it so it behaves as documented below. Do not edit any tests.

## Required behavior

{doc}
"""

PROMPT = """Write a short, clear task description for a programmer. They must implement the
Python function below in `{file}`. Describe the required behavior and edge cases in plain
language. Do not write code.

Signature: {signature}
Docstring:
{doc}
"""


def _llm(cand: Candidate):
    """Optional: ask Claude to rewrite the requirement. Only signature and docstring are sent."""
    try:
        import anthropic
        msg = anthropic.Anthropic().messages.create(
            model=os.environ.get("TASKFORGE_MODEL", "claude-sonnet-5-5"), max_tokens=600,
            messages=[{"role": "user", "content": PROMPT.format(
                file=cand.file, signature=cand.signature, doc=cand.docstring)}])
        return msg.content[0].text.strip()
    except Exception:
        return None


def write_instruction(cand: Candidate, use_llm: bool = False) -> str:
    body = _llm(cand) if use_llm else None
    if body:
        return f"# Implement `{cand.name}`\n\nFile: `{cand.file}`. Do not edit tests.\n\n{body}\n"
    return TEMPLATE.format(name=cand.name, signature=cand.signature,
                           file=cand.file, doc=cand.docstring)


def leaks_solution(instruction: str, cand: Candidate, min_len: int = 25) -> bool:
    """True if a non-trivial line of the original body appears in the instruction."""
    body = cand.source.splitlines()[1:]
    for line in body:
        s = line.strip()
        if len(s) >= min_len and not s.startswith(('"""', "'''")) and s in instruction:
            # lines that come from the docstring itself are allowed
            if s not in cand.docstring:
                return True
    return False
