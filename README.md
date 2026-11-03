# forge-kit

Scaffold modular FastAPI apps on [forge-runtime](https://github.com/ardavanshamroshan/forge-runtime) + [forge-console](https://github.com/ardavanshamroshan/forge-console).

CLI copies a project template: bootstrap (runtime providers + lifespan hooks), RouteServiceProvider, thin console entry, modules, SQLAlchemy async, Alembic, Redis, health routes, tests.

## Why

**forge-runtime** boots an app. **forge-console** is the shared Typer CLI. **forge-kit** answers: give me a project that already matches our modular FastAPI standard.

`forge init` copies:

- Provider-based bootstrap on forge-runtime (settings → config callables)
- Composable lifespan hooks from forge-runtime (`redis_*`, `engine_shutdown`)
- Thin `app/console` entry that calls `forge_console.create_cli`
- Module folder conventions (stubs live in forge-console)
- SQLAlchemy async + Alembic + Redis wiring
- Health routes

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
app/providers/             # RouteServiceProvider only (core providers in runtime)
app/http/                  # shared HTTP boundary (controllers, middlewares, schemas)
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
  config/
  routes/
  database/          # migrations/ seeders/ factories/
  app/
    providers/
    http/
      controllers/ middlewares/ schemas/ dependencies/
    models/ repositories/ services/ policies/
    events/ listeners/
```
## Guidelines

**Template**

- Must depend on forge-runtime + forge-console (never reimplement Application / CLI guts)
- Keep product/auth code out of the template
- Stubs and commands ship in **forge-console**, not this template

**Provider order**

1. LoggingServiceProvider  
2. EventBusServiceProvider  
3. AccessServiceProvider (Gate / Policy)  
4. SQLAlchemyServiceProvider (`soft_deletes` + `on_boot` → `database.connection`)  
5. RedisServiceProvider  
6. FastAPIServiceProvider (`on_startup` / `on_shutdown` hooks)  
7. RouteServiceProvider (app)  

**Where to change what**

| Change | Where |
|--------|-------|
| New bind/helper / lifespan | forge-runtime |
| New console command / stub | forge-console |
| New empty-app default / layout | forge-kit template |
| Domain feature / RouteServiceProvider | product app |

Prefer additive template changes. Breaking stub paths → document for existing apps (Savad).

## Updating the stack

Order matters: **runtime first**, then consumers. Skip the NestJS Savad API unless you are intentionally migrating it onto forge.

```text
origin/main (forge-runtime)
        ↓ git pull + uv sync
   forge-runtime (local editable)
        ↓ uv sync
   forge-console
        ↓ pull + optional template edits + uv sync
   forge-kit
        ↓ uv sync + wire new APIs in app code
   product FastAPI apps (kit-shaped)
        ✗
   Savad Nest API — out of scope for this guideline
```

### 1. forge-runtime

```bash
cd /path/to/forge-runtime
git checkout main
git pull origin main
uv sync --extra sqlalchemy --extra redis --extra dev
```

Merge feature PRs into `main` before pulling. Editable apps/console pick this up next.

### 2. forge-console

Editable path dep on `../forge-runtime`. No code change unless you add CLI for a new runtime feature.

```bash
cd /path/to/forge-console
git checkout main
git pull origin main
uv sync --extra dev
```

### 3. forge-kit

```bash
cd /path/to/forge-kit
git checkout main
git pull origin main
uv sync
```

When runtime gains APIs used by new apps, update `templates/default` on a branch, then merge to `main`:

| Runtime piece | Template touch |
|---------------|----------------|
| SoftDeletes | re-export from `database/base.py` |
| AccessServiceProvider / Gate | wire in `bootstrap/application.py` |
| EventBusServiceProvider | wire in `bootstrap/application.py` |
| lifespan hooks | already used by `FastAPIServiceProvider` config |
| SQLAlchemy `on_boot` / `soft_deletes` | `SQLAlchemyServiceProvider` config in bootstrap |

Existing scaffolds are **not** rewritten by `forge init`. Document breaking template paths for product apps.

### 4. Product FastAPI app (kit-shaped)

```bash
cd /path/to/product-app
git pull                    # if the app repo tracks changes
uv sync                     # editable forge-runtime / forge-console
```

Then in app code as needed:

- Models: inherit `SoftDeletes`; Alembic `deleted_at` + prefer partial unique indexes
- Repos: `instance.delete()` / `restore()` / `force_delete(session)`
- Bootstrap: register Gate policies / `before` / `ability_resolver`
- Optional: listen on `EventBus`

### 5. Savad Nest API

Not a forge consumer. Do **not** run these steps against it. Rebuild on kit only as a separate migration project.

### Checklist after a runtime release

- [ ] Runtime `main` pulled
- [ ] Console `main` pulled; `uv sync`
- [ ] Kit `main` pulled; template updated if new defaults needed
- [ ] Each product FastAPI app: `uv sync` + wire new APIs + migrate DB if SoftDeletes
- [ ] Savad Nest API left alone

## Develop this repo

```bash
uv sync
uv run forge init demo --path /tmp \
  --core /path/to/forge-runtime \
  --console /path/to/forge-console
```
