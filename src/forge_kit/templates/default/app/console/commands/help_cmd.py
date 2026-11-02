from __future__ import annotations

from rich.console import Console
from rich.table import Table

from app.console.catalog import COMMANDS, GROUPS


def print_all() -> None:
    console = Console()
    console.print("[bold]Project console[/bold]")
    console.print("Usage: [cyan]uv run console <command>[/cyan]")
    console.print("Details: [cyan]uv run console help <topic>[/cyan]\n")

    by_group: dict[str, list[tuple[str, dict]]] = {}
    for name, meta in COMMANDS.items():
        by_group.setdefault(meta["group"], []).append((name, meta))

    for group_key, title in GROUPS.items():
        items = by_group.get(group_key, [])
        if not items:
            continue
        table = Table(title=title, show_header=True, header_style="bold")
        table.add_column("Command", style="cyan")
        table.add_column("Summary")
        for name, meta in items:
            table.add_row(name, meta["summary"])
        console.print(table)
        console.print()


def print_group(topic: str) -> None:
    console = Console()
    title = GROUPS.get(topic, topic)
    table = Table(title=f"{title} commands", show_header=True, header_style="bold")
    table.add_column("Command", style="cyan")
    table.add_column("Summary")
    found = False
    for name, meta in COMMANDS.items():
        if meta["group"] == topic or name.startswith(f"{topic}:"):
            table.add_row(name, meta["summary"])
            found = True
    if not found:
        console.print(f"[red]Unknown help topic:[/red] {topic}")
        return
    console.print(table)
    console.print("\nTip: [cyan]uv run console help <command>[/cyan] for full details.")


def print_command(name: str) -> None:
    console = Console()
    meta = COMMANDS.get(name)
    if meta is None:
        # allow "module" style already handled; try prefix match
        matches = [key for key in COMMANDS if key.startswith(f"{name}:")]
        if matches:
            print_group(name)
            return
        console.print(f"[red]Unknown command:[/red] {name}")
        console.print("Run [cyan]uv run console help[/cyan] to list commands.")
        return

    console.print(f"[bold cyan]{name}[/bold cyan]")
    console.print(meta["summary"])
    console.print(f"\n[bold]Usage[/bold]\n  {meta['usage']}")
    if meta["args"]:
        console.print("\n[bold]Arguments[/bold]")
        for arg, desc in meta["args"]:
            console.print(f"  [green]{arg}[/green]  {desc}")
    if meta["examples"]:
        console.print("\n[bold]Examples[/bold]")
        for example in meta["examples"]:
            console.print(f"  [dim]{example}[/dim]")
    console.print()
