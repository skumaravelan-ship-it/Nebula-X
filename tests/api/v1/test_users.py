"""Tests for the Users API endpoints."""

from __future__ import annotations

import pytest
from httpx import AsyncClient


ORG_URL = "/api/v1/organizations"
BASE_URL = "/api/v1/users"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

async def _create_org(client: AsyncClient, name: str = "Test Org", slug: str = "test-org") -> dict:
    resp = await client.post(ORG_URL + "/", json={"name": name, "slug": slug})
    assert resp.status_code == 201, resp.text
    return resp.json()


async def _create_user(
    client: AsyncClient,
    org_id: str,
    email: str = "user@example.com",
    full_name: str = "Test User",
    role: str = "learner",
) -> dict:
    resp = await client.post(
        BASE_URL + "/",
        json={
            "email": email,
            "full_name": full_name,
            "role": role,
            "organization_id": org_id,
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestCreateUser:
    async def test_create_returns_201(self, async_client: AsyncClient) -> None:
        org = await _create_org(async_client)
        data = await _create_user(async_client, org["id"])
        assert data["email"] == "user@example.com"
        assert data["full_name"] == "Test User"
        assert data["role"] == "learner"
        assert data["organization_id"] == org["id"]

    async def test_create_with_invalid_org_returns_404(self, async_client: AsyncClient) -> None:
        fake_org = "00000000-0000-0000-0000-000000000000"
        resp = await async_client.post(
            BASE_URL + "/",
            json={
                "email": "x@x.com",
                "full_name": "X Y",
                "role": "learner",
                "organization_id": fake_org,
            },
        )
        assert resp.status_code == 404

    async def test_create_duplicate_email_returns_409(self, async_client: AsyncClient) -> None:
        org = await _create_org(async_client)
        await _create_user(async_client, org["id"], email="dup@example.com")
        resp = await async_client.post(
            BASE_URL + "/",
            json={
                "email": "dup@example.com",
                "full_name": "Another",
                "role": "admin",
                "organization_id": org["id"],
            },
        )
        assert resp.status_code == 409


class TestListUsers:
    async def test_list_returns_paginated(self, async_client: AsyncClient) -> None:
        org = await _create_org(async_client)
        await _create_user(async_client, org["id"], email="a@a.com", full_name="Alice")
        await _create_user(async_client, org["id"], email="b@b.com", full_name="Bob")

        resp = await async_client.get(BASE_URL + "/", params={"page": 1, "size": 10})
        assert resp.status_code == 200
        body = resp.json()
        assert body["total"] == 2

    async def test_list_filter_by_org(self, async_client: AsyncClient) -> None:
        org1 = await _create_org(async_client, name="Org 1", slug="org-1")
        org2 = await _create_org(async_client, name="Org 2", slug="org-2")
        await _create_user(async_client, org1["id"], email="a@a.com")
        await _create_user(async_client, org2["id"], email="b@b.com")

        resp = await async_client.get(
            BASE_URL + "/", params={"organization_id": org1["id"]}
        )
        assert resp.status_code == 200
        assert resp.json()["total"] == 1


class TestGetUser:
    async def test_get_existing_returns_200(self, async_client: AsyncClient) -> None:
        org = await _create_org(async_client)
        user = await _create_user(async_client, org["id"])
        resp = await async_client.get(f"{BASE_URL}/{user['id']}")
        assert resp.status_code == 200
        assert resp.json()["id"] == user["id"]


class TestUpdateUser:
    async def test_update_returns_200(self, async_client: AsyncClient) -> None:
        org = await _create_org(async_client)
        user = await _create_user(async_client, org["id"])
        resp = await async_client.patch(
            f"{BASE_URL}/{user['id']}", json={"full_name": "Updated Name"}
        )
        assert resp.status_code == 200
        assert resp.json()["full_name"] == "Updated Name"


class TestDeleteUser:
    async def test_delete_returns_204(self, async_client: AsyncClient) -> None:
        org = await _create_org(async_client)
        user = await _create_user(async_client, org["id"])
        resp = await async_client.delete(f"{BASE_URL}/{user['id']}")
        assert resp.status_code == 204

        resp = await async_client.get(f"{BASE_URL}/{user['id']}")
        assert resp.status_code == 404
