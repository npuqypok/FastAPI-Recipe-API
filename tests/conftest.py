"""Pytest configuration."""

import asyncio

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from database import Base, engine
from main import app


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def test_app():
    """Create database tables before tests."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield app

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client(test_app):
    """Create test client."""
    async with AsyncClient(
        transport=ASGITransport(app=test_app), base_url="http://test"
    ) as ac:
        yield ac
