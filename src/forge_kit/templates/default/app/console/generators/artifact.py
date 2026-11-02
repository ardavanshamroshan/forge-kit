from __future__ import annotations

from pathlib import Path

import typer

from app.console import stubs_engine
from app.console.module_registry import module_path
from app.console.naming import pascal, snake
from app.console.paths import DATABASE_DIR, ROOT


def _ensure_module(module: str) -> Path:
    path = module_path(module)
    if not path.exists():
        typer.secho(f"Module not found: {module}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)
    return path


def _append_export(init_file: Path, symbol: str, import_line: str) -> None:
    init_file.parent.mkdir(parents=True, exist_ok=True)
    if not init_file.exists():
        init_file.write_text(f"{import_line}\n\n__all__ = [{symbol!r}]\n", encoding="utf-8")
        return
    text = init_file.read_text(encoding="utf-8")
    if symbol in text:
        return
    if "__all__" in text:
        text = text.replace("__all__ = [", f"__all__ = [{symbol!r}, ", 1)
        if import_line not in text:
            text = import_line + "\n" + text
    else:
        text = text.rstrip() + f"\n{import_line}\n\n__all__ = [{symbol!r}]\n"
    init_file.write_text(text, encoding="utf-8")


def make_controller(module: str, name: str) -> Path:
    root = _ensure_module(module)
    snake_name = snake(name)
    path = root / "controllers" / f"{snake_name}_controller.py"
    content = stubs_engine.render("controller.py.stub", tag=module, snake=snake_name)
    if not stubs_engine.write(path, content):
        typer.secho(f"Already exists: {path}", fg=typer.colors.YELLOW)
        return path
    return path


def make_model(module: str, name: str) -> Path:
    root = _ensure_module(module)
    snake_name = snake(name)
    class_name = pascal(name)
    path = root / "models" / f"{snake_name}.py"
    content = stubs_engine.render(
        "model.py.stub",
        class_name=class_name,
        table=(
            f"{module}_{snake_name}s"
            if not snake_name.endswith("s")
            else f"{module}_{snake_name}"
        ),
    )
    if not stubs_engine.write(path, content):
        typer.secho(f"Already exists: {path}", fg=typer.colors.YELLOW)
        return path
    _append_export(
        root / "models" / "__init__.py",
        class_name,
        f"from modules.{module}.models.{snake_name} import {class_name}",
    )
    return path


def make_repository(module: str, name: str) -> Path:
    root = _ensure_module(module)
    snake_name = snake(name)
    class_name = pascal(name)
    path = root / "repositories" / f"{snake_name}_repository.py"
    content = stubs_engine.render(
        "repository.py.stub",
        module=module,
        class_name=class_name,
        snake=snake_name,
    )
    if not stubs_engine.write(path, content):
        typer.secho(f"Already exists: {path}", fg=typer.colors.YELLOW)
        return path
    _append_export(
        root / "repositories" / "__init__.py",
        f"{class_name}Repository",
        f"from modules.{module}.repositories.{snake_name}_repository import "
        f"{class_name}Repository, get_{snake_name}_repository",
    )
    return path


def make_service(module: str, name: str) -> Path:
    root = _ensure_module(module)
    snake_name = snake(name)
    class_name = pascal(name)
    path = root / "services" / f"{snake_name}_service.py"
    content = stubs_engine.render(
        "service.py.stub",
        module=module,
        class_name=class_name,
        snake=snake_name,
    )
    if not stubs_engine.write(path, content):
        typer.secho(f"Already exists: {path}", fg=typer.colors.YELLOW)
        return path
    _append_export(
        root / "services" / "__init__.py",
        f"{class_name}Service",
        f"from modules.{module}.services.{snake_name}_service import "
        f"{class_name}Service, get_{snake_name}_service",
    )
    return path


def make_schema(module: str, name: str) -> Path:
    root = _ensure_module(module)
    snake_name = snake(name)
    class_name = pascal(name)
    path = root / "schemas" / f"{snake_name}.py"
    content = stubs_engine.render("schema.py.stub", class_name=class_name)
    if not stubs_engine.write(path, content):
        typer.secho(f"Already exists: {path}", fg=typer.colors.YELLOW)
        return path
    _append_export(
        root / "schemas" / "__init__.py",
        f"{class_name}Read",
        f"from modules.{module}.schemas.{snake_name} import {class_name}Read, {class_name}Create",
    )
    return path


def make_policy(module: str, name: str) -> Path:
    root = _ensure_module(module)
    snake_name = snake(name)
    path = root / "policies" / f"{snake_name}.py"
    stubs_engine.write(path, stubs_engine.render("policy.py.stub", class_name=pascal(name)))
    return path


def make_event(module: str, name: str) -> Path:
    root = _ensure_module(module)
    snake_name = snake(name)
    path = root / "events" / f"{snake_name}.py"
    stubs_engine.write(path, stubs_engine.render("event.py.stub", class_name=pascal(name)))
    return path


def make_enum(module: str, name: str) -> Path:
    root = _ensure_module(module)
    snake_name = snake(name)
    path = root / "enums" / f"{snake_name}.py"
    (root / "enums").mkdir(exist_ok=True)
    init = root / "enums" / "__init__.py"
    if not init.exists():
        stubs_engine.write(init, stubs_engine.render("empty_init.py.stub"))
    stubs_engine.write(path, stubs_engine.render("enum.py.stub", class_name=pascal(name)))
    return path


def make_exception(name: str) -> Path:
    snake_name = snake(name)
    class_name = pascal(name)
    if not class_name.endswith("Error"):
        class_name += "Error"
    path = ROOT / "app" / "exceptions" / f"{snake_name}.py"
    stubs_engine.write(path, stubs_engine.render("exception.py.stub", class_name=class_name))
    return path


def make_helper(name: str) -> Path:
    snake_name = snake(name)
    path = ROOT / "app" / "helpers" / f"{snake_name}.py"
    stubs_engine.write(path, stubs_engine.render("helper.py.stub", snake=snake_name))
    return path


def make_middleware(name: str) -> Path:
    snake_name = snake(name)
    path = ROOT / "app" / "middleware" / f"{snake_name}.py"
    stubs_engine.write(path, stubs_engine.render("middleware.py.stub", snake=snake_name))
    return path


def make_provider(name: str) -> Path:
    snake_name = snake(name)
    path = ROOT / "app" / "providers" / f"{snake_name}.py"
    stubs_engine.write(path, stubs_engine.render("provider.py.stub", snake=snake_name))
    return path


def make_job(module: str, name: str) -> Path:
    root = _ensure_module(module)
    snake_name = snake(name)
    path = root / "jobs" / f"{snake_name}.py"
    (root / "jobs").mkdir(exist_ok=True)
    init = root / "jobs" / "__init__.py"
    if not init.exists():
        stubs_engine.write(init, stubs_engine.render("empty_init.py.stub"))
    stubs_engine.write(
        path,
        stubs_engine.render("job.py.stub", class_name=pascal(name), snake=snake_name),
    )
    return path


def make_listener(module: str, name: str) -> Path:
    root = _ensure_module(module)
    snake_name = snake(name)
    path = root / "listeners" / f"{snake_name}.py"
    (root / "listeners").mkdir(exist_ok=True)
    init = root / "listeners" / "__init__.py"
    if not init.exists():
        stubs_engine.write(init, stubs_engine.render("empty_init.py.stub"))
    stubs_engine.write(
        path,
        stubs_engine.render("listener.py.stub", class_name=pascal(name), snake=snake_name),
    )
    return path


def make_factory(module: str, name: str) -> Path:
    root = _ensure_module(module)
    snake_name = snake(name)
    path = root / "factories" / f"{snake_name}.py"
    (root / "factories").mkdir(exist_ok=True)
    init = root / "factories" / "__init__.py"
    if not init.exists():
        stubs_engine.write(init, stubs_engine.render("empty_init.py.stub"))
    stubs_engine.write(
        path,
        stubs_engine.render("factory.py.stub", class_name=pascal(name), snake=snake_name),
    )
    return path


def make_seeder(name: str) -> Path:
    snake_name = snake(name)
    class_name = pascal(name)
    path = DATABASE_DIR / "seeders" / f"{snake_name}_seeder.py"
    stubs_engine.write(
        path,
        stubs_engine.render("seeder.py.stub", class_name=class_name, snake=snake_name),
    )
    return path
