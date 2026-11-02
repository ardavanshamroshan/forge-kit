from __future__ import annotations

import json
from pathlib import Path

from app.console.paths import MODULES_DIR, REGISTRY_PATH


def _default_registry() -> dict:
    modules: dict[str, dict] = {}
    if MODULES_DIR.exists():
        for path in sorted(MODULES_DIR.iterdir()):
            if path.is_dir() and not path.name.startswith(("_", ".")):
                modules[path.name] = {"enabled": True}
    return {"modules": modules}


def load_registry() -> dict:
    if not REGISTRY_PATH.exists():
        data = _default_registry()
        save_registry(data)
        return data
    return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))


def save_registry(data: dict) -> None:
    MODULES_DIR.mkdir(parents=True, exist_ok=True)
    REGISTRY_PATH.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def list_modules() -> dict[str, dict]:
    data = load_registry()
    disk = {
        path.name
        for path in MODULES_DIR.iterdir()
        if path.is_dir() and not path.name.startswith(("_", "."))
    }
    modules = data.setdefault("modules", {})
    for name in disk:
        modules.setdefault(name, {"enabled": True})
    for name in list(modules):
        if name not in disk:
            modules.pop(name)
    save_registry(data)
    return modules


def get_module(name: str) -> dict | None:
    return list_modules().get(name)


def register_module(name: str, *, enabled: bool = True) -> None:
    data = load_registry()
    data.setdefault("modules", {})[name] = {"enabled": enabled}
    save_registry(data)


def set_enabled(name: str, enabled: bool) -> None:
    data = load_registry()
    modules = data.setdefault("modules", {})
    if name not in modules:
        raise KeyError(name)
    modules[name]["enabled"] = enabled
    save_registry(data)


def unregister_module(name: str) -> None:
    data = load_registry()
    data.setdefault("modules", {}).pop(name, None)
    save_registry(data)


def module_path(name: str) -> Path:
    return MODULES_DIR / name


def is_enabled(name: str) -> bool:
    meta = get_module(name)
    return bool(meta and meta.get("enabled", True))
