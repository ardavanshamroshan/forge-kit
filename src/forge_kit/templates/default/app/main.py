"""Compatibility re-export — prefer public.index:app."""

from public.index import app, application

__all__ = ["app", "application"]
