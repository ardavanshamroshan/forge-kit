"""ASGI entry re-export for tests, console, and uvicorn shortcuts."""

from bootstrap.application import app, application

__all__ = ["app", "application"]
