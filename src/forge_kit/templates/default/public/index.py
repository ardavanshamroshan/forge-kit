"""HTTP front controller.

    uvicorn public.index:app --reload
"""

from __future__ import annotations

import time
from pathlib import Path

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

# Boot timestamp
FORGE_START = time.perf_counter()

BASE_PATH = Path(__file__).resolve().parent.parent
MAINTENANCE_FLAG = BASE_PATH / "storage" / "framework" / "maintenance"


async def _maintenance(_request: Request) -> JSONResponse:
    return JSONResponse(
        {"message": "Service Unavailable", "status": "maintenance"},
        status_code=503,
    )


if MAINTENANCE_FLAG.exists():
    app = Starlette(
        routes=[
            Route("/", _maintenance, methods=["GET", "HEAD", "OPTIONS"]),
            Route(
                "/{path:path}",
                _maintenance,
                methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD"],
            ),
        ]
    )
    application = None
else:
    from bootstrap.application import app, application

__all__ = ["FORGE_START", "app", "application"]
