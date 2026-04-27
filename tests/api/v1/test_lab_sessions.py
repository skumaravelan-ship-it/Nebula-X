"""Tests for the Lab Sessions API endpoints."""

from __future__ import annotations

import pytest
from httpx import AsyncClient


ORG_URL = "/api/v1/organizations"
USER_URL = "/api/v1/users"
BASE_URL = "/api/v1/lab-sessions"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

async def _setup_org_and_user(
    client: AsyncClient,
    org_slug: str = "lab-org",
    email: str = "lab@test.com",
) -> tuple[dict, dict]:
    """Create an org and a user, returning both."""
    org = (await client.post(ORG_URL + "/", json={"name": "Lab Org", "slug": org_slug})).json()
    user = (
        await client.post(
            USER_URL + "/",
            json={
                "email": email,
                "full_name": "Lab User",
                "role": "learner",
                "organization_id": org["id"],
            },
        )
    ).json()
    return org, user


async def _create_lab_session(
    client: AsyncClient,
    org_id: str,
    user_id: str,
    title: str = "Test Lab",
    lab_type: str = "kubernetes",
) -> dict:
    resp = await client.post(
        BASE_URL + "/",
        json={
            "title": title,
            "lab_type": lab_type,
            "organization_id": org_id,
            "user_id": user_id,
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestCreateLabSession:
    async def test_create_returns_201(self, async_client: AsyncClient) -> None:
        org, user = await _setup_org_and_user(async_client)
        data = await _create_lab_session(async_client, org["id"], user["id"])
        assert data["title"] == "Test Lab"
        assert data["status"] == "pending"
        assert data["lab_type"] == "kubernetes"

    async def test_create_with_invalid_user_returns_404(self, async_client: AsyncClient) -> None:
        org, _ = await _setup_org_and_user(async_client, org_slug="inv-user-org", email="inv@t.com")
        fake_user = "00000000-0000-0000-0000-000000000000"
        resp = await async_client.post(
            BASE_URL + "/",
            json={
                "title": "Fail Lab",
                "lab_type": "docker",
                "organization_id": org["id"],
                "user_id": fake_user,
            },
        )
        assert resp.status_code == 404


class TestListLabSessions:
    async def test_list_returns_paginated(self, async_client: AsyncClient) -> None:
        org, user = await _setup_org_and_user(async_client)
        await _create_lab_session(async_client, org["id"], user["id"], title="Lab A")
        await _create_lab_session(async_client, org["id"], user["id"], title="Lab B")

        resp = await async_client.get(BASE_URL + "/", params={"page": 1, "size": 10})
        assert resp.status_code == 200
        assert resp.json()["total"] == 2

    async def test_list_filter_by_status(self, async_client: AsyncClient) -> None:
        org, user = await _setup_org_and_user(async_client)
        await _create_lab_session(async_client, org["id"], user["id"])

        resp = await async_client.get(BASE_URL + "/", params={"status": "pending"})
        assert resp.status_code == 200
        assert resp.json()["total"] == 1

        resp = await async_client.get(BASE_URL + "/", params={"status": "active"})
        assert resp.status_code == 200
        assert resp.json()["total"] == 0


class TestGetLabSession:
    async def test_get_existing_returns_200(self, async_client: AsyncClient) -> None:
        org, user = await _setup_org_and_user(async_client)
        lab = await _create_lab_session(async_client, org["id"], user["id"])
        resp = await async_client.get(f"{BASE_URL}/{lab['id']}")
        assert resp.status_code == 200
        assert resp.json()["id"] == lab["id"]


class TestUpdateLabSession:
    async def test_update_returns_200(self, async_client: AsyncClient) -> None:
        org, user = await _setup_org_and_user(async_client)
        lab = await _create_lab_session(async_client, org["id"], user["id"])
        resp = await async_client.patch(
            f"{BASE_URL}/{lab['id']}", json={"title": "Updated Title"}
        )
        assert resp.status_code == 200
        assert resp.json()["title"] == "Updated Title"


class TestStatusTransition:
    async def test_valid_transition_returns_200(self, async_client: AsyncClient) -> None:
        org, user = await _setup_org_and_user(async_client)
        lab = await _create_lab_session(async_client, org["id"], user["id"])

        # PENDING → PROVISIONING
        resp = await async_client.patch(
            f"{BASE_URL}/{lab['id']}/status", json={"status": "provisioning"}
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "provisioning"

        # PROVISIONING → ACTIVE
        resp = await async_client.patch(
            f"{BASE_URL}/{lab['id']}/status", json={"status": "active"}
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "active"

    async def test_invalid_transition_returns_422(self, async_client: AsyncClient) -> None:
        org, user = await _setup_org_and_user(async_client)
        lab = await _create_lab_session(async_client, org["id"], user["id"])

        # PENDING → ACTIVE is not allowed (must go through PROVISIONING)
        resp = await async_client.patch(
            f"{BASE_URL}/{lab['id']}/status", json={"status": "active"}
        )
        assert resp.status_code == 422


class TestDeleteLabSession:
    async def test_delete_returns_204(self, async_client: AsyncClient) -> None:
        org, user = await _setup_org_and_user(async_client)
        lab = await _create_lab_session(async_client, org["id"], user["id"])
        resp = await async_client.delete(f"{BASE_URL}/{lab['id']}")
        assert resp.status_code == 204

        resp = await async_client.get(f"{BASE_URL}/{lab['id']}")
        assert resp.status_code == 404
