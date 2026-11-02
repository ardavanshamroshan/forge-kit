from __future__ import annotations

import sys

import typer


def ask(prompt: str, value: str | None = None, *, default: str | None = None) -> str:
    if value is not None and value.strip():
        return value.strip()
    if not sys.stdin.isatty() and default is None:
        typer.secho(f"Missing required value: {prompt}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)
    result = typer.prompt(prompt, default=default) if default is not None else typer.prompt(prompt)
    result = result.strip()
    if not result:
        typer.secho("Value cannot be empty.", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)
    return result


def confirm(prompt: str, *, default: bool = False) -> bool:
    if not sys.stdin.isatty():
        return default
    return typer.confirm(prompt, default=default)
