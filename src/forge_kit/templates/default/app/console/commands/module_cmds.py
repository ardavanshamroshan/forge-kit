from __future__ import annotations

import shutil

import typer
from rich.console import Console
from rich.table import Table

from app.console.generators.module import create_module
from app.console.module_registry import (
    get_module,
    list_modules,
    module_path,
    set_enabled,
    unregister_module,
)
from app.console.naming import module_name
from app.console.prompts import ask, confirm


def cmd_module_list() -> None:
    modules = list_modules()
    table = Table(title="Modules")
    table.add_column("Name", style="cyan")
    table.add_column("Enabled")
    table.add_column("Path")
    for name, meta in sorted(modules.items()):
        enabled = "yes" if meta.get("enabled", True) else "no"
        table.add_row(name, enabled, str(module_path(name)))
    Console().print(table)


def cmd_module_show(name: str | None) -> None:
    name = module_name(ask("Module name", name))
    meta = get_module(name)
    if meta is None:
        typer.secho(f"Module not found: {name}", fg=typer.colors.RED, err=True)
        raise typer.Exit(1)
    path = module_path(name)
    console = Console()
    console.print(f"[bold]{name}[/bold]")
    console.print(f"Enabled: {meta.get('enabled', True)}")
    console.print(f"Path: {path}")
    config = path / "config" / "settings.py"
    console.print(f"Config: {'yes' if config.exists() else 'no'} ({config})")
    if path.exists():
        parts = sorted(p.name for p in path.iterdir() if p.is_dir() and p.name != "__pycache__")
        console.print("Folders: " + ", ".join(parts))


def cmd_module_make(name: str | None) -> None:
    name = ask("Module name", name)
    path = create_module(name)
    typer.secho(f"Created module: {path.name}", fg=typer.colors.GREEN)
    typer.echo(f"  {path}")
    typer.echo("Registered and enabled. Restart API to mount routes.")


def cmd_module_enable(name: str | None) -> None:
    name = module_name(ask("Module name", name))
    try:
        set_enabled(name, True)
    except KeyError:
        typer.secho(f"Module not found: {name}", fg=typer.colors.RED, err=True)
        raise typer.Exit(1) from None
    typer.secho(f"Enabled: {name}", fg=typer.colors.GREEN)


def cmd_module_deactivate(name: str | None) -> None:
    name = module_name(ask("Module name", name))
    try:
        set_enabled(name, False)
    except KeyError:
        typer.secho(f"Module not found: {name}", fg=typer.colors.RED, err=True)
        raise typer.Exit(1) from None
    typer.secho(f"Deactivated: {name}", fg=typer.colors.YELLOW)


def cmd_module_delete(name: str | None) -> None:
    name = module_name(ask("Module name", name))
    path = module_path(name)
    if not path.exists() and get_module(name) is None:
        typer.secho(f"Module not found: {name}", fg=typer.colors.RED, err=True)
        raise typer.Exit(1)
    if not confirm(f"Delete module '{name}' from disk?", default=False):
        typer.echo("Cancelled.")
        raise typer.Exit(0)
    if path.exists():
        shutil.rmtree(path)
    unregister_module(name)
    typer.secho(f"Deleted: {name}", fg=typer.colors.GREEN)


def cmd_module_status(name: str | None) -> None:
    if name:
        name = module_name(name)
        meta = get_module(name)
        if meta is None:
            typer.secho(f"Module not found: {name}", fg=typer.colors.RED, err=True)
            raise typer.Exit(1)
        state = "enabled" if meta.get("enabled", True) else "disabled"
        typer.echo(f"{name}: {state}")
        return
    cmd_module_list()
