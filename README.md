<div align="center">
  <img src="https://raw.githubusercontent.com/ardavanshamroshan/forge-kit/main/.github/readme/banner.png" alt="Forge Kit" width="100%">
</div>

<p align="center"><a href="#create-a-project">Create a project</a> · <a href="#inspect-what-changed">Inspect the result</a> · <a href="#generated-layout">Generated layout</a> · <a href="#develop-this-repo">Development</a> · <a href="README.fa.md" lang="fa" dir="rtl">معرفی فارسی</a></p>

# Forge Kit

When I started building FastAPI services, I wanted the project structure, service registration and terminal commands I relied on in Laravel. I wrote a shared Python core and a CLI, then built Forge Kit to wire them into each new project.

Generate a modular FastAPI application with async SQLAlchemy, Alembic, Redis and a CLI for creating modules. The generated project keeps its domain code under `modules/`.

```mermaid
flowchart LR
  K[Forge Kit] -->|generates| A[FastAPI application]
  A -->|startup and service providers| R[Forge Runtime]
  A -->|commands and generators| C[Forge Console]
```

[Forge Runtime](https://github.com/ardavanshamroshan/forge-runtime) starts the application. [Forge Console](https://github.com/ardavanshamroshan/forge-console) supplies the commands. Each is a separate editable dependency.

## Create a project

Use Python 3.12+ and uv. Start in an empty directory. Keep all three checkouts beside the generated app so its editable dependencies stay available.

```bash
git clone https://github.com/ardavanshamroshan/forge-runtime.git
git clone https://github.com/ardavanshamroshan/forge-console.git
git clone https://github.com/ardavanshamroshan/forge-kit.git
cd forge-kit
uv sync
uv run forge init shop-api --path .. --core ../forge-runtime --console ../forge-console
cd ../shop-api
uv sync
uv run python -m unittest discover -s tests -v
uv run python -m app.console module:make courses
uv run python -m app.console module:list
```

The smoke test imports the generated app and checks the health route without starting external services. If your shell sets `LOG_FORMAT`, use a Python logging format such as `%(message)s`. The module command creates `modules/courses/`.

For the running application, configure PostgreSQL and Redis in the generated `.env` and start both services. Run `uv run uvicorn public.index:app --port 8000`, then use a second terminal.

```bash
curl -fsS http://127.0.0.1:8000/health
# {"status":"ok"}
```

The separate `/health/db` and `/health/redis` endpoints check the backing services.

## Inspect what changed

1. Run `uv run python -m app.console module:list` in the generated application. Find the enabled `courses` module.
2. Open `modules/courses/routes/` and compare its contents with `modules/courses/app/`. Put the HTTP entry point in the routes directory and the operation it calls in the application directory.
3. Run `uv run python -m unittest discover -s tests -v` again. The health check should still pass after module creation.

## Why

The [generator](src/forge_kit/cli.py) applies a shared [project template](src/forge_kit/templates/default/). Applications get the same startup and command structure while retaining their own domain modules.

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

## Non-goals

The generator runs locally. Authentication and domain-specific features belong to the application. The command implementations live in Forge Console.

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
uv run forge init my-app --core ../forge-runtime --console ../forge-console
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

Document path changes for existing applications that use the affected templates.

## Updating the stack

Update Forge Runtime first, followed by the console, generator and consuming applications.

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

### Checklist after a runtime release

- [ ] Runtime `main` pulled
- [ ] Console `main` pulled; `uv sync`
- [ ] Kit `main` pulled; template updated if new defaults needed
- [ ] Each product FastAPI app: `uv sync` + wire new APIs + migrate DB if SoftDeletes

## Develop this repo

```bash
uv sync
uv run forge init demo --path /tmp \
  --core /path/to/forge-runtime \
  --console /path/to/forge-console
```
