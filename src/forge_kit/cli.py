from __future__ import annotations

import re
import shutil
from pathlib import Path
from typing import Annotated, Optional

import typer

cli = typer.Typer(
    name="forge",
    help="Scaffold modular FastAPI apps on forge-runtime.",
    add_completion=False,
    no_args_is_help=True,
)

DEFAULT_CORE = Path("/Users/ardavan/Projects/AI/PythonProjects/forge-runtime")
DEFAULT_CONSOLE = Path("/Users/ardavan/Projects/AI/PythonProjects/forge-console")
TEMPLATE_ROOT = Path(__file__).resolve().parent / "templates" / "default"


@cli.callback()
def _root() -> None:
    """Scaffold modular FastAPI apps on forge-runtime."""


def _slug(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "app"


def _title(name: str) -> str:
    return " ".join(part.capitalize() for part in re.split(r"[-_\s]+", name) if part)


def _replace_in_tree(root: Path, mapping: dict[str, str]) -> None:
    for path in root.rglob("*"):
        if path.is_dir():
            continue
        if path.suffix in {".pyc", ".png", ".jpg"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        original = text
        for key, value in mapping.items():
            text = text.replace(key, value)
        if text != original:
            path.write_text(text, encoding="utf-8")


@cli.command("init")
def init(
    name: Annotated[
        Optional[str],
        typer.Argument(help="Project directory / package name"),
    ] = None,
    path: Annotated[
        Optional[Path],
        typer.Option("--path", "-p", help="Parent directory (default: cwd)"),
    ] = None,
    core_path: Annotated[
        Path,
        typer.Option("--core", help="Path to forge-runtime for editable install"),
    ] = DEFAULT_CORE,
    console_path: Annotated[
        Path,
        typer.Option("--console", help="Path to forge-console for editable install"),
    ] = DEFAULT_CONSOLE,
) -> None:
    """Create a new FastAPI project from the default template."""
    if not name:
        name = typer.prompt("Project name")
    name = name.strip()
    if not name:
        typer.secho("Project name required", fg=typer.colors.RED, err=True)
        raise typer.Exit(1)

    parent = (path or Path.cwd()).resolve()
    target = parent / name
    if target.exists():
        typer.secho(f"Target exists: {target}", fg=typer.colors.RED, err=True)
        raise typer.Exit(1)

    if not TEMPLATE_ROOT.exists():
        typer.secho(f"Template missing: {TEMPLATE_ROOT}", fg=typer.colors.RED, err=True)
        raise typer.Exit(1)

    shutil.copytree(TEMPLATE_ROOT, target)

    # Rename templated files
    pyproject_tpl = target / "pyproject.toml.tpl"
    if pyproject_tpl.exists():
        pyproject_tpl.rename(target / "pyproject.toml")
    readme_tpl = target / "README.md.tpl"
    if readme_tpl.exists():
        readme_tpl.rename(target / "README.md")
    env_example = target / ".env.example"
    env_file = target / ".env"
    if env_example.exists() and not env_file.exists():
        shutil.copy(env_example, env_file)

    mapping = {
        "{{PROJECT_NAME}}": name.replace("_", "-").lower(),
        "{{PROJECT_TITLE}}": _title(name),
        "{{PROJECT_SLUG}}": _slug(name).replace("-", "_"),
        "{{CORE_PATH}}": str(core_path.resolve()),
        "{{CONSOLE_PATH}}": str(console_path.resolve()),
    }
    _replace_in_tree(target, mapping)

    typer.secho(f"Created {target}", fg=typer.colors.GREEN)
    typer.echo("Next:")
    typer.echo(f"  cd {target}")
    typer.echo("  uv sync")
    typer.echo("  uv run uvicorn public.index:app --reload")
    typer.echo("  uv run console help")


def main() -> None:
    cli()


if __name__ == "__main__":
    main()
