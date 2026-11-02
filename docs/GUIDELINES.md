# Guidelines — forge-kit

## Template rules

- Template **must** depend on forge-runtime (never reimplement Application/Provider)
- Keep Academy product code **out** of the template (no auth/JWT/users)
- Console + stubs ship **inside** the template (copied into each app)
- Module shape stays stable:

```text
modules/<feature>/
  config/ controllers/ routes/ services/ repositories/
  models/ schemas/ policies/ events/ dependencies/
```

## Provider order (template)

1. Logging
2. Database (SQLAlchemy)
3. Redis
4. FastAPI (lifespan owns `app.state.redis` + engine dispose)
5. Route (mount web + enabled module routers)

## When to change kit vs runtime

| Change | Where |
|--------|-------|
| New bind/helper on Application | forge-runtime |
| New console command / stub | forge-kit template |
| Domain feature | product app |

## Init compatibility

- Prefer additive template changes
- Breaking stub paths → document migration for existing apps (Savad)

## Testing

- Kit package: `tests/test_init.py` (scaffold smoke)
- After init: generated app `pytest` + `console help`
