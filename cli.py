import json
import sys

import click

from .pipeline import generate
from .validator import validate_task


@click.group()
def main():
    """TaskForge: build validated coding tasks from a Python repo."""


@main.command("generate")
@click.option("--repo", required=True, type=click.Path(exists=True, file_okay=False))
@click.option("--src", required=True, help="Source package directory inside the repo, e.g. src/click")
@click.option("--out", default="out", show_default=True)
@click.option("--max-tasks", default=5, show_default=True)
@click.option("--llm", is_flag=True, help="Use Claude to rewrite requirements (needs ANTHROPIC_API_KEY).")
def generate_cmd(repo, src, out, max_tasks, llm):
    """Mine, build, package and validate tasks."""
    report = generate(repo, src, out, max_tasks, llm, log=click.echo)
    click.echo(f"\n{report['valid']} valid task(s) written to {out}/tasks")
    sys.exit(0 if report["valid"] else 1)


@main.command("validate")
@click.argument("task_dir", type=click.Path(exists=True, file_okay=False))
def validate_cmd(task_dir):
    """Re-run the validation gate on one task folder."""
    res = validate_task(task_dir)
    click.echo(json.dumps({k: v for k, v in res.items() if not k.startswith("log_")}, indent=2))
    sys.exit(0 if res["valid"] else 1)
