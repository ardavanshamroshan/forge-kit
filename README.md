# forge-kit

Scaffold modular FastAPI apps on [forge-runtime](https://github.com/ardavanshamroshan/forge-runtime).

CLI copies a full project template: bootstrap, providers, Typer console, modules, SQLAlchemy async, Alembic, Redis, health routes, tests.

## Why

**forge-runtime** boots an app. **forge-kit** answers: give me a project that already matches our modular FastAPI standard.

`forge init` copies:

- Provider-based bootstrap on forge-runtime
- Console (`module:*`, `make:*`, `migrate:*`, `route:list`)
- Module folder conventions + stubs
- SQLAlchemy async + Alembic + Redis wiring
- Health routes + pytest skeleton

## Who uses what

| Audience | Tool |
|----------|------|
| New backend | `forge init` |
| Boot library only | forge-runtime |
| Savad Academy API | product app aligned to kit shape; depends on forge-runtime |

Savad was **not** regenerated with `init` (history / auth / CI). Same architecture as the template.

## Non-goals

- Not a hosted SaaS generator
- No Academy domain in the template (auth/users stay in Savad)
- Path/editable forge-runtime is fine for local use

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
```

If `name` omitted, CLI prompts.

`init` will:

1. Copy `templates/default` → `<path>/<name>`
2. Rewrite `{{PROJECT_*}}` and `{{CORE_PATH}}`
3. Write `pyproject.toml` with editable `forge-runtime`
4. Copy `.env.example` → `.env`

## After init

```bash
cd my-app
uv sync
# edit .env — DB_* / REDIS_* / APP_*
uv run uvicorn public.index:app --reload --port 8000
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

### forge-runtime path

Generated `pyproject.toml`:

```toml
dependencies = [
  "forge-runtime[sqlalchemy,redis]",
]

[tool.uv.sources]
forge-runtime = { path = "/absolute/path/to/forge-runtime", editable = true }
```

Change with `--core` on init, or edit `[tool.uv.sources]` later.

### ASGI

- Preferred: `public.index:app` (front controller)
- Boot: `bootstrap/application.py`
- Alias: `app.main:app`

Maintenance: touch `storage/framework/maintenance` → 503.

## Generated layout

```text
public/index.py            # HTTP front controller (uvicorn target)
bootstrap/application.py   # forge-runtime Application + providers
app/providers/             # Logging, Database, Redis, FastAPI, Route
app/console/               # Typer project console
config/                    # nested pydantic settings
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

- Must depend on forge-runtime (never reimplement Application/Provider)
- Keep product/auth code out of the template
- Console + stubs ship inside the template

**Provider order**

1. Logging  
2. Database  
3. Redis  
4. FastAPI (lifespan owns redis + engine dispose)  
5. Route  

**Where to change what**

| Change | Where |
|--------|-------|
| New bind/helper on Application | forge-runtime |
| New console command / stub | forge-kit template |
| Domain feature | product app |

Prefer additive template changes. Breaking stub paths → document for existing apps (Savad).

## Develop this repo

```bash
uv sync
uv run pytest
uv run forge init demo --path /tmp
```
