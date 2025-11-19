"""Tests for main FastAPI application."""

import pytest


@pytest.mark.asyncio
async def test_root(client):
    """Test root endpoint."""
    response = await client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


@pytest.mark.asyncio
async def test_get_recipes(client):
    """Test get all recipes endpoint."""
    response = await client.get("/recipes")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
