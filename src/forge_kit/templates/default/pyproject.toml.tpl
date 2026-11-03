[project]
name = "{{PROJECT_NAME}}"
version = "0.1.0"
description = "{{PROJECT_TITLE}} — FastAPI modular app"
readme = "README.md"
requires-python = ">=3.12"
dependencies = [
  "forge-runtime[sqlalchemy,redis]",
  "forge-console",
  "uvicorn[standard]>=0.32.0",
  "pydantic-settings>=2.6.0",
  "pydantic[email]>=2.10.0",
  "alembic>=1.14.0",
  "typer>=0.15.0",
  "rich>=13.9.0",
]

[project.scripts]
console = "app.console:main"

[dependency-groups]
dev = [
  "ruff>=0.8.0",
]

[tool.uv.sources]
forge-runtime = { path = "{{CORE_PATH}}", editable = true }
forge-console = { path = "{{CONSOLE_PATH}}", editable = true }


[tool.ruff]
line-length = 100
target-version = "py312"
src = ["."]

[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["app", "bootstrap", "config", "database", "modules", "public", "routes"]
