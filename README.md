# forge-kit

Scaffold modular FastAPI apps on [`forge-runtime`](https://github.com/ardavanshamroshan/forge-runtime).

CLI copies a full project template: bootstrap, providers, Typer console, modules, SQLAlchemy async, Alembic, Redis, health routes, tests.

## Install

```bash
# from clone
cd forge-kit
uv sync
uv run forge --help
```

Or tool install:

```bash
uv tool install -e /path/to/forge-kit
forge --help
```

## Create an app

```bash
uv run forge init my-app
# optional:
uv run forge init my-app --path ~/Projects --core /path/to/forge-runtime
```

Then:

```bash
cd my-app
cp .env.example .env   # already copied on init
uv sync
uv run uvicorn bootstrap.application:app --reload
uv run console help
uv run console module:make demo
uv run console route:list
uv run pytest
```

## Docs

- [Introduction](docs/INTRODUCTION.md)
- [Usage](docs/USAGE.md)
- [Guidelines](docs/GUIDELINES.md)

## Layout of generated apps

```text
bootstrap/application.py   # forge-runtime Application + providers
app/providers/             # Logging, Database, Redis, FastAPI, Route
app/console/               # Typer artisan-style CLI
config/                    # nested pydantic settings
database/                  # connection, redis, alembic migrations
modules/                   # feature modules + _registry.json
routes/web.py              # health
```

## Develop this repo

```bash
uv sync
uv run pytest
uv run forge init demo --path /tmp
```
