# Introduction — forge-kit

## Why

**forge-runtime** boots an app. **forge-kit** answers: “give me a whole project that already looks like our modular FastAPI standard.”

One command (`forge init`) copies:

- Provider-based bootstrap on forge-runtime
- Console (`module:*`, `make:*`, `migrate:*`, `route:list`)
- Module folder conventions + stubs
- SQLAlchemy async + Alembic + Redis wiring
- Health routes + pytest skeleton

## Who uses what

| Audience | Tool |
|----------|------|
| New backend | `forge init` |
| Library authors extending boot | forge-runtime only |
| Savad Academy API | product app aligned to kit shape; depends on forge-runtime |

Savad was **not** regenerated with `init` (preserves git history / auth / CI). It follows the same architecture as the template.

## Non-goals

- Not a hosted SaaS generator
- Does not ship Academy domain (auth/users stay in Savad)
- Does not publish forge-runtime to PyPI by itself (path/editable OK for now)
