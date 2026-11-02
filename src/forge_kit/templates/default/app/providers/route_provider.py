from __future__ import annotations

import importlib
import logging

from forge_runtime.provider import Provider

from app.console.module_registry import list_modules
from routes.web import router as web_router

logger = logging.getLogger(__name__)


class RouteProvider(Provider):
    provider_key = "route"

    def boot(self) -> None:
        self.app.include_router(web_router)
        for name, meta in list_modules().items():
            if not meta.get("enabled", True):
                continue
            module_path = f"modules.{name}.routes.api"
            try:
                mod = importlib.import_module(module_path)
            except ModuleNotFoundError:
                logger.debug("No routes for module %s", name)
                continue
            router = getattr(mod, "router", None)
            if router is None:
                continue
            prefix = getattr(mod, "PREFIX", f"/api/v1/{name}")
            tags = getattr(mod, "TAGS", [name])
            self.app.include_router(router, prefix=prefix, tags=tags)
            logger.info("Mounted module router %s at %s", name, prefix)
