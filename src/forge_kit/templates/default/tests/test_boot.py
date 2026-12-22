"""Verify the generated router without connecting to PostgreSQL or Redis."""

import asyncio
import unittest


class ApplicationBootTest(unittest.TestCase):
    def test_health_route(self):
        from public.index import app
        from routes.web import health

        self.assertIn("/health", app.openapi()["paths"])
        self.assertEqual(asyncio.run(health()), {"status": "ok"})
