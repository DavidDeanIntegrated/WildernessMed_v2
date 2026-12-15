"""HTTP boundaries of the Vercel-only private liveness probe."""
import asyncio
import importlib.util
from pathlib import Path

import httpx
import pytest

spec = importlib.util.spec_from_file_location("pipeline_service", Path(__file__).parents[1] / "main.py")
service = importlib.util.module_from_spec(spec)
spec.loader.exec_module(service)


@pytest.mark.parametrize("path, method, status", [
    ("/health", "GET", 200), ("/health", "HEAD", 200),
    ("/health", "POST", 405), ("/", "GET", 404), ("/verify", "POST", 404),
    ("/runs", "GET", 404), ("/knowledge/evidence", "GET", 404),
])
def test_liveness_only(path, method, status):
    async def check():
        transport = httpx.ASGITransport(app=service.app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.request(method, path)
        assert response.status_code == status
        assert response.headers["cache-control"] == "no-store"
        if method == "HEAD":
            assert not response.content
        elif status == 200:
            assert response.json() == {"status": "ok"}
        else:
            assert set(response.json()) == {"error"}

    asyncio.run(check())
