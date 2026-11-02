from __future__ import annotations

import re


def snake(value: str) -> str:
    value = value.strip().replace("-", "_").replace(" ", "_")
    value = re.sub(r"[^a-zA-Z0-9_]", "", value)
    value = re.sub(r"_+", "_", value)
    return value.lower().strip("_")


def pascal(value: str) -> str:
    parts = snake(value).split("_")
    return "".join(part.capitalize() for part in parts if part)


def module_name(value: str) -> str:
    name = snake(value)
    if not name or not name[0].isalpha():
        raise ValueError("Module name must start with a letter")
    return name
