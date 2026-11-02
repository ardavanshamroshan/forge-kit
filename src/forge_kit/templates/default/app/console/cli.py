from __future__ import annotations

import shutil

import typer
from rich.console import Console
from rich.table import Table

from app.console import alembic_runner
from app.console.commands.help_cmd import print_all, print_command, print_group
from app.console.commands.routes_list import collect_routes, print_routes
from app.console.generators import artifact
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

cli = typer.Typer(
    name="console",
    help="Project console — artisan-style project commands.",
    add_completion=False,
    no_args_is_help=True,
)
rich = Console()


@cli.callback()
def _root() -> None:
    """Project console — artisan-style project commands."""


@cli.command("help")
def help_command(
    topic: str | None = typer.Argument(None, help="Command or group name"),
) -> None:
    """Show help for all commands or a topic."""
    if topic is None:
        print_all()
    elif topic in {"module", "make", "migrate", "route", "general"}:
        print_group(topic)
    else:
        print_command(topic)


@cli.command("route:list")
def route_list(
    method: str | None = typer.Option(None, "--method", "-m"),
    path: str | None = typer.Option(None, "--path", "-p"),
    name: str | None = typer.Option(None, "--name", "-n"),
) -> None:
    """List registered FastAPI routes."""
    from app.main import app as fastapi_app

    rows = collect_routes(fastapi_app, method=method, path=path, name=name)
    print_routes(rows)


@cli.command("module:list")
def module_list() -> None:
    """List modules and enabled status."""
    table = Table(title="Modules")
    table.add_column("Name", style="cyan")
    table.add_column("Enabled")
    table.add_column("Path")
    for name, meta in list_modules().items():
        enabled = "yes" if meta.get("enabled", True) else "no"
        table.add_row(name, enabled, str(module_path(name)))
    rich.print(table)


@cli.command("module:show")
def module_show(name: str | None = typer.Argument(None)) -> None:
    """Show details for one module."""
    name = module_name(ask("Module name", name))
    meta = get_module(name)
    if meta is None:
        rich.print(f"[red]Module not found:[/red] {name}")
        raise typer.Exit(code=1)
    path = module_path(name)
    rich.print(f"[bold]{name}[/bold]")
    rich.print(f"enabled: {meta.get('enabled', True)}")
    rich.print(f"path: {path}")
    config = path / "config" / "settings.py"
    rich.print(f"config: {'yes' if config.exists() else 'no'} ({config})")
    folders = sorted(p.name for p in path.iterdir() if p.is_dir() and p.name != "__pycache__")
    rich.print(f"folders: {', '.join(folders)}")


@cli.command("module:make")
def module_make(name: str | None = typer.Argument(None)) -> None:
    """Create a new module with stubs and config."""
    name = ask("Module name", name)
    path = create_module(name)
    rich.print(f"[green]Created module[/green] {path.name} at {path}")
    rich.print("Mount happens automatically when enabled (via RouteProvider).")


@cli.command("module:enable")
def module_enable(name: str | None = typer.Argument(None)) -> None:
    """Enable a module."""
    name = module_name(ask("Module name", name))
    try:
        set_enabled(name, True)
    except KeyError:
        rich.print(f"[red]Module not found:[/red] {name}")
        raise typer.Exit(code=1) from None
    rich.print(f"[green]Enabled[/green] {name}")


@cli.command("module:deactivate")
def module_deactivate(name: str | None = typer.Argument(None)) -> None:
    """Disable a module."""
    name = module_name(ask("Module name", name))
    try:
        set_enabled(name, False)
    except KeyError:
        rich.print(f"[red]Module not found:[/red] {name}")
        raise typer.Exit(code=1) from None
    rich.print(f"[yellow]Deactivated[/yellow] {name}")


@cli.command("module:delete")
def module_delete(name: str | None = typer.Argument(None)) -> None:
    """Delete a module from disk and registry."""
    name = module_name(ask("Module name", name))
    path = module_path(name)
    if not path.exists():
        rich.print(f"[red]Module not found:[/red] {name}")
        raise typer.Exit(code=1)
    if not confirm(f"Delete module '{name}' permanently?", default=False):
        rich.print("Cancelled.")
        raise typer.Exit(code=0)
    shutil.rmtree(path)
    unregister_module(name)
    rich.print(f"[green]Deleted[/green] {name}")


@cli.command("module:status")
def module_status(name: str | None = typer.Argument(None)) -> None:
    """Show enabled/disabled status for modules."""
    if name:
        name = module_name(name)
        meta = get_module(name)
        if meta is None:
            rich.print(f"[red]Module not found:[/red] {name}")
            raise typer.Exit(code=1)
        state = "enabled" if meta.get("enabled", True) else "disabled"
        rich.print(f"{name}: {state}")
        return
    module_list()


def _module_and_name(
    module: str | None,
    name: str | None,
    *,
    name_prompt: str,
) -> tuple[str, str]:
    module = module_name(ask("Module name", module))
    name = ask(name_prompt, name)
    return module, name


@cli.command("make:controller")
def make_controller_cmd(
    module: str | None = typer.Argument(None),
    name: str | None = typer.Argument(None),
) -> None:
    module, name = _module_and_name(module, name, name_prompt="Controller name")
    path = artifact.make_controller(module, name)
    rich.print(f"[green]Created[/green] {path}")


@cli.command("make:model")
def make_model_cmd(
    module: str | None = typer.Argument(None),
    name: str | None = typer.Argument(None),
) -> None:
    module, name = _module_and_name(module, name, name_prompt="Model name")
    path = artifact.make_model(module, name)
    rich.print(f"[green]Created[/green] {path}")


@cli.command("make:repository")
def make_repository_cmd(
    module: str | None = typer.Argument(None),
    name: str | None = typer.Argument(None),
) -> None:
    module, name = _module_and_name(module, name, name_prompt="Repository name")
    path = artifact.make_repository(module, name)
    rich.print(f"[green]Created[/green] {path}")


@cli.command("make:service")
def make_service_cmd(
    module: str | None = typer.Argument(None),
    name: str | None = typer.Argument(None),
) -> None:
    module, name = _module_and_name(module, name, name_prompt="Service name")
    path = artifact.make_service(module, name)
    rich.print(f"[green]Created[/green] {path}")


@cli.command("make:schema")
def make_schema_cmd(
    module: str | None = typer.Argument(None),
    name: str | None = typer.Argument(None),
) -> None:
    module, name = _module_and_name(module, name, name_prompt="Schema name")
    path = artifact.make_schema(module, name)
    rich.print(f"[green]Created[/green] {path}")


@cli.command("make:policy")
def make_policy_cmd(
    module: str | None = typer.Argument(None),
    name: str | None = typer.Argument(None),
) -> None:
    module, name = _module_and_name(module, name, name_prompt="Policy name")
    path = artifact.make_policy(module, name)
    rich.print(f"[green]Created[/green] {path}")


@cli.command("make:event")
def make_event_cmd(
    module: str | None = typer.Argument(None),
    name: str | None = typer.Argument(None),
) -> None:
    module, name = _module_and_name(module, name, name_prompt="Event name")
    path = artifact.make_event(module, name)
    rich.print(f"[green]Created[/green] {path}")


@cli.command("make:enum")
def make_enum_cmd(
    module: str | None = typer.Argument(None),
    name: str | None = typer.Argument(None),
) -> None:
    module, name = _module_and_name(module, name, name_prompt="Enum name")
    path = artifact.make_enum(module, name)
    rich.print(f"[green]Created[/green] {path}")


@cli.command("make:exception")
def make_exception_cmd(name: str | None = typer.Argument(None)) -> None:
    name = ask("Exception name", name)
    path = artifact.make_exception(name)
    rich.print(f"[green]Created[/green] {path}")


@cli.command("make:helper")
def make_helper_cmd(name: str | None = typer.Argument(None)) -> None:
    name = ask("Helper name", name)
    path = artifact.make_helper(name)
    rich.print(f"[green]Created[/green] {path}")


@cli.command("make:middleware")
def make_middleware_cmd(name: str | None = typer.Argument(None)) -> None:
    name = ask("Middleware name", name)
    path = artifact.make_middleware(name)
    rich.print(f"[green]Created[/green] {path}")


@cli.command("make:provider")
def make_provider_cmd(name: str | None = typer.Argument(None)) -> None:
    name = ask("Provider name", name)
    path = artifact.make_provider(name)
    rich.print(f"[green]Created[/green] {path}")


@cli.command("make:job")
def make_job_cmd(
    module: str | None = typer.Argument(None),
    name: str | None = typer.Argument(None),
) -> None:
    module, name = _module_and_name(module, name, name_prompt="Job name")
    path = artifact.make_job(module, name)
    rich.print(f"[green]Created[/green] {path}")


@cli.command("make:listener")
def make_listener_cmd(
    module: str | None = typer.Argument(None),
    name: str | None = typer.Argument(None),
) -> None:
    module, name = _module_and_name(module, name, name_prompt="Listener name")
    path = artifact.make_listener(module, name)
    rich.print(f"[green]Created[/green] {path}")


@cli.command("make:factory")
def make_factory_cmd(
    module: str | None = typer.Argument(None),
    name: str | None = typer.Argument(None),
) -> None:
    module, name = _module_and_name(module, name, name_prompt="Factory name")
    path = artifact.make_factory(module, name)
    rich.print(f"[green]Created[/green] {path}")


@cli.command("make:seeder")
def make_seeder_cmd(name: str | None = typer.Argument(None)) -> None:
    name = ask("Seeder name", name)
    path = artifact.make_seeder(name)
    rich.print(f"[green]Created[/green] {path}")


@cli.command("make:migration")
def make_migration_cmd(
    message: str | None = typer.Argument(None),
    empty: bool = typer.Option(False, "--empty", help="Create empty revision"),
) -> None:
    message = ask("Migration message", message)
    args = ["revision", "-m", message]
    if not empty:
        args.append("--autogenerate")
    code = alembic_runner.run_alembic(*args)
    raise typer.Exit(code=code)


@cli.command("migrate")
def migrate_cmd() -> None:
    """Run pending migrations."""
    raise typer.Exit(code=alembic_runner.run_alembic("upgrade", "head"))


@cli.command("migrate:fresh")
def migrate_fresh_cmd() -> None:
    """Reset database and re-run all migrations."""
    if not confirm("This will wipe migration state (downgrade base). Continue?", default=False):
        rich.print("Cancelled.")
        raise typer.Exit(code=0)
    code = alembic_runner.run_alembic("downgrade", "base")
    if code != 0:
        raise typer.Exit(code=code)
    raise typer.Exit(code=alembic_runner.run_alembic("upgrade", "head"))


@cli.command("migrate:rollback")
def migrate_rollback_cmd(steps: str | None = typer.Argument(None)) -> None:
    """Rollback migrations."""
    steps = ask("Steps to rollback", steps, default="1")
    raise typer.Exit(code=alembic_runner.run_alembic("downgrade", f"-{steps}"))


@cli.command("migrate:status")
def migrate_status_cmd() -> None:
    """Show current migration revision."""
    code = alembic_runner.run_alembic("current")
    if code != 0:
        raise typer.Exit(code=code)
    raise typer.Exit(code=alembic_runner.run_alembic("history", "--verbose"))


def main() -> None:
    cli()


if __name__ == "__main__":
    main()
