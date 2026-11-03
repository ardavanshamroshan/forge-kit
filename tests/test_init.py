from pathlib import Path

from typer.testing import CliRunner

from forge_kit.cli import cli

runner = CliRunner()


def test_init_creates_project(tmp_path: Path) -> None:
    core = Path("/Users/ardavan/Projects/AI/PythonProjects/forge-runtime")
    console = Path("/Users/ardavan/Projects/AI/PythonProjects/forge-console")
    result = runner.invoke(
        cli,
        [
            "init",
            "demo-app",
            "--path",
            str(tmp_path),
            "--core",
            str(core),
            "--console",
            str(console),
        ],
    )
    assert result.exit_code == 0, result.output
    root = tmp_path / "demo-app"
    assert (root / "pyproject.toml").exists()
    assert (root / "bootstrap" / "application.py").exists()
    assert (root / "app" / "providers" / "route_provider.py").exists()
    assert (root / "app" / "console" / "__init__.py").exists()
    assert not (root / "app" / "main.py").exists()
    assert not (root / "app" / "providers" / "fastapi_provider.py").exists()
    boot = (root / "bootstrap" / "application.py").read_text(encoding="utf-8")
    assert "redis_startup" in boot
    assert "engine_shutdown" in boot
    assert "SQLAlchemyProvider" in boot
    assert "soft_deletes" in boot
    assert "AccessProvider" in boot
    assert "EventBusProvider" in boot
    assert "RouteProvider" in boot
    base = (root / "database" / "base.py").read_text(encoding="utf-8")
    assert "SoftDeletes" in base
    text = (root / "pyproject.toml").read_text(encoding="utf-8")
    assert "forge-runtime" in text
    assert "forge-console" in text
    assert str(core) in text
    assert str(console) in text
