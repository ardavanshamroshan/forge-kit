# Usage — forge-kit

## Install CLI

```bash
cd /path/to/forge-kit
uv sync
uv run forge --help
```

Optional global tool:

```bash
uv tool install -e /path/to/forge-kit
forge --help
```

## Init a project

```bash
uv run forge init my-app
uv run forge init my-app --path ~/Projects
uv run forge init my-app --core /path/to/forge-runtime
```

If `name` is omitted, CLI prompts.

`init` will:

1. Copy `templates/default` → `<path>/<name>`
2. Rewrite `{{PROJECT_*}}` and `{{CORE_PATH}}` placeholders
3. Write `pyproject.toml` with editable `forge-runtime`
4. Copy `.env.example` → `.env`

## After init

```bash
cd my-app
uv sync
# edit .env — DB_* / REDIS_* / APP_*
uv run uvicorn bootstrap.application:app --reload --port 8000
```

### Console

```bash
uv run console help
uv run console module:make courses
uv run console module:list
uv run console module:enable courses
uv run console module:deactivate courses
uv run console make:model courses Course
uv run console make:controller courses CourseController
uv run console migrate
uv run console migrate:status
uv run console route:list
```

Missing args are prompted.

### Tests

```bash
uv run pytest
```

Default test env uses sqlite memory + fake-friendly settings via `tests/conftest.py`.

## Pointing at forge-runtime

Generated `pyproject.toml`:

```toml
dependencies = [
  "forge-runtime[sqlalchemy,redis]",
  # ...
]

[tool.uv.sources]
forge-runtime = { path = "/absolute/path/to/forge-runtime", editable = true }
```

Change `--core` on init, or edit `[tool.uv.sources]` later.

## ASGI entry

- Preferred: `bootstrap.application:app`
- Alias: `app.main:app` (re-export)
