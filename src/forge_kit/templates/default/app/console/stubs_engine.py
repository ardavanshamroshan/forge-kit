from __future__ import annotations

from pathlib import Path

from app.console.paths import STUBS_DIR


def render(stub_name: str, **context: str) -> str:
    path = STUBS_DIR / stub_name
    text = path.read_text(encoding="utf-8")
    for key, value in context.items():
        text = text.replace("{{ " + key + " }}", value)
        text = text.replace("{{" + key + "}}", value)
    return text


def write(path: Path, content: str, *, force: bool = False) -> bool:
    if path.exists() and not force:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return True
