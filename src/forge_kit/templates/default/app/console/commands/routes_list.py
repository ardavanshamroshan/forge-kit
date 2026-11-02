from __future__ import annotations

from dataclasses import dataclass

from fastapi import FastAPI
from fastapi.routing import APIRoute, iter_route_contexts
from rich.console import Console
from rich.table import Table

SKIP_METHODS = frozenset({"HEAD"})


@dataclass(frozen=True, slots=True)
class RouteRow:
    methods: str
    path: str
    name: str
    tags: str
    endpoint: str


def collect_routes(
    app: FastAPI,
    *,
    method: str | None = None,
    path: str | None = None,
    name: str | None = None,
) -> list[RouteRow]:
    method_filter = method.upper() if method else None
    path_filter = path.lower() if path else None
    name_filter = name.lower() if name else None

    rows: list[RouteRow] = []
    for context in iter_route_contexts(app.routes):
        if not isinstance(context.original_route, APIRoute):
            continue

        route: APIRoute = context.original_route
        methods = sorted(m for m in (context.methods or set()) if m not in SKIP_METHODS)
        if method_filter and method_filter not in methods:
            continue

        route_path = context.path
        if path_filter and path_filter not in route_path.lower():
            continue

        route_name = context.name or ""
        if name_filter and name_filter not in route_name.lower():
            continue

        endpoint_fn = context.endpoint or route.endpoint
        endpoint = f"{endpoint_fn.__module__}.{endpoint_fn.__name__}"
        rows.append(
            RouteRow(
                methods="|".join(methods),
                path=route_path,
                name=route_name,
                tags=",".join(route.tags or []),
                endpoint=endpoint,
            )
        )

    rows.sort(key=lambda row: (row.path, row.methods))
    return rows


def print_routes(rows: list[RouteRow]) -> None:
    table = Table(title="Route list", show_lines=False)
    table.add_column("Method", style="cyan", no_wrap=True)
    table.add_column("URI", style="green")
    table.add_column("Name", style="magenta")
    table.add_column("Tags")
    table.add_column("Action", style="dim")

    for row in rows:
        table.add_row(row.methods, row.path, row.name, row.tags, row.endpoint)

    console = Console()
    console.print(table)
    console.print(f"[dim]{len(rows)} route(s)[/dim]")
