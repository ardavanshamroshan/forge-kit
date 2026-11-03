"""App console entry — shared implementation in forge-console."""

from forge_console.cli import create_cli

cli = create_cli(
    name="console",
    help_text="Project console.",
    asgi_app="public.index:app",
    mount_hint="via RouteServiceProvider",
)


def main() -> None:
    cli()
