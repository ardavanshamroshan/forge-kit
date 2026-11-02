from pathlib import Path

from typer.testing import CliRunner

from forge_kit.cli import cli

runner = CliRunner()


def test_init_creates_project(tmp_path: Path) -> None:
    core = Path("/Users/ardavan/Projects/AI/PythonProjects/forge-runtime")
    result = runner.invoke(
        cli,
        ["init", "demo-app", "--path", str(tmp_path), "--core", str(core)],
    )
    assert result.exit_code == 0, result.output
    root = tmp_path / "demo-app"
    assert (root / "pyproject.toml").exists()
    assert (root / "bootstrap" / "application.py").exists()
    assert (root / "app" / "providers" / "route_provider.py").exists()
    assert (root / "app" / "console" / "cli.py").exists()
    text = (root / "pyproject.toml").read_text(encoding="utf-8")
    assert "forge-runtime" in text
    assert str(core) in text
