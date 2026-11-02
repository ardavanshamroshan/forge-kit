from __future__ import annotations

from pathlib import Path

import typer

from app.console import stubs_engine
from app.console.module_registry import module_path, register_module
from app.console.naming import module_name, pascal


def create_module(raw_name: str) -> Path:
    name = module_name(raw_name)
    class_name = pascal(name)
    root = module_path(name)
    if root.exists():
        typer.secho(f"Module already exists: {name}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)

    ctx = {"module": name, "class_name": class_name}

    files = {
        root / "__init__.py": stubs_engine.render("module/__init__.py.stub", **ctx),
        root / "config" / "__init__.py": stubs_engine.render("module/config_init.py.stub", **ctx),
        root / "config" / "settings.py": stubs_engine.render(
            "module/config_settings.py.stub", **ctx
        ),
        root / "routes" / "__init__.py": stubs_engine.render("module/routes_init.py.stub", **ctx),
        root / "routes" / "api.py": stubs_engine.render("module/routes_api.py.stub", **ctx),
        root / "controllers" / "__init__.py": stubs_engine.render(
            "module/controllers_init.py.stub", **ctx
        ),
        root / "controllers" / f"{name}_controller.py": stubs_engine.render(
            "module/controller.py.stub", **ctx
        ),
        root / "services" / "__init__.py": stubs_engine.render("empty_init.py.stub"),
        root / "repositories" / "__init__.py": stubs_engine.render("empty_init.py.stub"),
        root / "models" / "__init__.py": stubs_engine.render("empty_init.py.stub"),
        root / "schemas" / "__init__.py": stubs_engine.render("empty_init.py.stub"),
        root / "policies" / "__init__.py": stubs_engine.render("empty_init.py.stub"),
        root / "events" / "__init__.py": stubs_engine.render("empty_init.py.stub"),
        root / "dependencies" / "__init__.py": stubs_engine.render("empty_init.py.stub"),
    }
    for path, content in files.items():
        stubs_engine.write(path, content)

    register_module(name, enabled=True)
    return root
