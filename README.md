# forge-kit

Scaffold modular FastAPI apps on [forge-runtime](https://github.com/ardavanshamroshan/forge-runtime) + [forge-console](https://github.com/ardavanshamroshan/forge-console).

CLI copies a project template: bootstrap (runtime providers + lifespan hooks), RouteProvider, thin console entry, modules, SQLAlchemy async, Alembic, Redis, health routes, tests.

## Why

**forge-runtime** boots an app. **forge-console** is the shared Typer CLI. **forge-kit** answers: give me a project that already matches our modular FastAPI standard.

`forge init` copies:

- Provider-based bootstrap on forge-runtime (settings → config callables)
- Composable lifespan hooks from forge-runtime (`redis_*`, `engine_shutdown`)
- Thin `app/console` entry that calls `forge_console.create_cli`
- Module folder conventions (stubs live in forge-console)
- SQLAlchemy async + Alembic + Redis wiring
- Health routes + pytest skeleton

## Who uses what

| Audience | Tool |
|----------|------|
| New backend | `forge init` |
| Boot library only | forge-runtime |
| Shared CLI / stubs | forge-console |
| Savad Academy API | product app aligned to kit shape; vendors runtime + console |

Savad was **not** regenerated with `init` (history / auth / CI). Same architecture as the template.

## Non-goals

- Not a hosted SaaS generator
- No Academy domain in the template (auth/users stay in Savad)
- Console implementation does **not** live in this repo (forge-console)
- Path/editable forge-runtime + forge-console is fine for local use

## Install

```bash
cd /path/to/forge-kit
uv sync
uv run forge --help

# optional tool install
uv tool install -e /path/to/forge-kit
forge --help
```

## Usage — init

```bash
uv run forge init my-app
uv run forge init my-app --path ~/Projects
uv run forge init my-app --core /path/to/forge-runtime
uv run forge init my-app --console /path/to/forge-console
```

If `name` omitted, CLI prompts.

`init` will:

1. Copy `templates/default` → `<path>/<name>`
2. Rewrite `{{PROJECT_*}}`, `{{CORE_PATH}}`, `{{CONSOLE_PATH}}`
3. Write `pyproject.toml` with editable `forge-runtime` + `forge-console`
4. Copy `.env.example` → `.env`

## After init

```bash
cd my-app
uv sync
# edit .env — DB_* / REDIS_* / APP_*
uv run uvicorn public.index:app --reload --port 8000
```

### Console

Commands come from **forge-console**. App only brands the entry:

```python
from forge_console.cli import create_cli

cli = create_cli(name="console", help_text="My app console.", asgi_app="public.index:app")
```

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

Missing args are prompted. See [forge-console](https://github.com/ardavanshamroshan/forge-console) for the full command set.

### Tests

```bash
uv run pytest
```

### Dependency paths

Generated `pyproject.toml`:

```toml
dependencies = [
  "forge-runtime[sqlalchemy,redis]",
  "forge-console",
]

[tool.uv.sources]
forge-runtime = { path = "/absolute/path/to/forge-runtime", editable = true }
forge-console = { path = "/absolute/path/to/forge-console", editable = true }
```

Change with `--core` / `--console` on init, or edit `[tool.uv.sources]` later.

### ASGI

- Preferred: `public.index:app` (front controller)
- Boot: `bootstrap/application.py`

Maintenance: touch `storage/framework/maintenance` → 503.

## Generated layout

```text
public/index.py            # HTTP front controller (uvicorn target)
bootstrap/application.py   # forge-runtime providers + settings callables
app/providers/             # RouteProvider only (core providers in runtime)
app/console/               # thin entry → forge_console.create_cli
config/                    # nested pydantic settings (.env)
database/                  # connection, redis, alembic
modules/                   # feature modules + _registry.json
routes/web.py              # health
storage/framework/         # maintenance flag
```

Module shape:

```text
modules/<feature>/
  config/ controllers/ routes/ services/ repositories/
  models/ schemas/ policies/ events/ dependencies/
```

## Guidelines

**Template**

- Must depend on forge-runtime + forge-console (never reimplement Application / CLI guts)
- Keep product/auth code out of the template
- Stubs and commands ship in **forge-console**, not this template

**Provider order**

1. LoggingProvider  
2. SQLAlchemyProvider (`on_boot` → `database.connection`)  
3. RedisProvider  
4. FastAPIProvider (`on_startup` / `on_shutdown` hooks)  
5. RouteProvider (app)  

**Where to change what**

| Change | Where |
|--------|-------|
| New bind/helper / lifespan | forge-runtime |
| New console command / stub | forge-console |
| New empty-app default / layout | forge-kit template |
| Domain feature / RouteProvider | product app |

Prefer additive template changes. Breaking stub paths → document for existing apps (Savad).

## Develop this repo

```bash
uv sync
uv run pytest
uv run forge init demo --path /tmp \
  --core /path/to/forge-runtime \
  --console /path/to/forge-console
```
