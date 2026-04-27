"""Tests for the Organizations API endpoints."""

from __future__ import annotations

import pytest
from httpx import AsyncClient


BASE_URL = "/api/v1/organizations"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

async def _create_org(client: AsyncClient, name: str = "Acme Corp", slug: str = "acme-corp") -> dict:
    """Helper to create an organization and return the response JSON."""
    resp = await client.post(BASE_URL + "/", json={"name": name, "slug": slug})
    assert resp.status_code == 201, resp.text
    return resp.json()


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestCreateOrganization:
    async def test_create_returns_201(self, async_client: AsyncClient) -> None:
        data = await _create_org(async_client)
        assert data["name"] == "Acme Corp"
        assert data["slug"] == "acme-corp"
        assert data["is_active"] is True
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    async def test_create_auto_generates_slug(self, async_client: AsyncClient) -> None:
        resp = await async_client.post(BASE_URL + "/", json={"name": "My New Org"})
        assert resp.status_code == 201
        assert resp.json()["slug"] == "my-new-org"

    async def test_create_duplicate_slug_returns_409(self, async_client: AsyncClient) -> None:
        await _create_org(async_client, slug="dup-slug")
        resp = await async_client.post(BASE_URL + "/", json={"name": "Another", "slug": "dup-slug"})
        assert resp.status_code == 409


class TestListOrganizations:
    async def test_list_returns_paginated(self, async_client: AsyncClient) -> None:
        await _create_org(async_client, name="Org A", slug="org-a")
        await _create_org(async_client, name="Org B", slug="org-b")

        resp = await async_client.get(BASE_URL + "/", params={"page": 1, "size": 10})
        assert resp.status_code == 200
        body = resp.json()
        assert body["total"] == 2
        assert body["page"] == 1
        assert len(body["items"]) == 2


class TestGetOrganization:
    async def test_get_existing_returns_200(self, async_client: AsyncClient) -> None:
        org = await _create_org(async_client)
        resp = await async_client.get(f"{BASE_URL}/{org['id']}")
        assert resp.status_code == 200
        assert resp.json()["id"] == org["id"]

    async def test_get_nonexistent_returns_404(self, async_client: AsyncClient) -> None:
        fake_id = "00000000-0000-0000-0000-000000000000"
        resp = await async_client.get(f"{BASE_URL}/{fake_id}")
        assert resp.status_code == 404


class TestUpdateOrganization:
    async def test_update_returns_200(self, async_client: AsyncClient) -> None:
        org = await _create_org(async_client)
        resp = await async_client.patch(
            f"{BASE_URL}/{org['id']}",
            json={"name": "New Name"},
        )
        assert resp.status_code == 200
        assert resp.json()["name"] == "New Name"


class TestDeleteOrganization:
    async def test_delete_returns_204(self, async_client: AsyncClient) -> None:
        org = await _create_org(async_client)
        resp = await async_client.delete(f"{BASE_URL}/{org['id']}")
        assert resp.status_code == 204

        # Should no longer be found
        resp = await async_client.get(f"{BASE_URL}/{org['id']}")
        assert resp.status_code == 404
