from unittest.mock import AsyncMock, patch

import pytest
import pytest_asyncio

from bsm_api_client.api_client import BedrockServerManagerApi
from bsm_api_client.models import (
    AccessPreview,
    AccountPermissionsInfo,
    RegistrationResponse,
    SetAccountPermissions,
)


@pytest_asyncio.fixture
async def client():
    client = BedrockServerManagerApi("http://localhost", "admin", "password")
    yield client
    await client.close()


@pytest.mark.asyncio
async def test_generate_invite_token_default_and_custom(client):
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_call:
        mock_call.return_value = {
            "status": "success",
            "registration_url": "http://localhost/app/register/abc",
        }
        result = await client.users.async_generate_invite_token("moderator")
        assert isinstance(result, RegistrationResponse)
        mock_call.assert_called_once_with(
            "generate_registration_token",
            body={"role": "moderator"},
            authenticated=True,
            typed=True,
        )

    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_call:
        mock_call.return_value = {
            "status": "success",
            "registration_url": "http://localhost/app/register/def",
        }
        result = await client.users.async_generate_invite_token(
            "user",
            permission_mode="custom",
            permissions=["servers:read", "servers:lifecycle"],
        )
        assert isinstance(result, RegistrationResponse)
        mock_call.assert_called_once_with(
            "generate_registration_token",
            body={
                "role": "user",
                "permission_mode": "custom",
                "permissions": ["servers:read", "servers:lifecycle"],
            },
            authenticated=True,
            typed=True,
        )


@pytest.mark.asyncio
async def test_get_set_and_preview_user_permissions(client):
    info_payload = {
        "user_id": 2,
        "role": "user",
        "mode": "custom",
        "permissions": [
            "account:manage",
            "account:read",
            "servers:lifecycle",
            "servers:read",
        ],
        "effective_permissions": [
            "account:manage",
            "account:read",
            "servers:lifecycle",
            "servers:read",
        ],
        "policy_revision": "rev-1",
    }
    preview_payload = {
        "policy_revision": "rev-1",
        "requested_permissions": ["servers:read", "servers:lifecycle"],
        "effective_permissions": [
            "account:manage",
            "account:read",
            "servers:lifecycle",
            "servers:read",
        ],
        "unavailable_permissions": [],
        "server_permissions": {},
    }

    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_call:
        mock_call.return_value = info_payload
        got = await client.users.async_get_user_permissions(2)
        assert isinstance(got, AccountPermissionsInfo)
        assert got.mode == "custom"
        mock_call.assert_called_once_with(
            "get_account_permissions",
            parameters={"user_id": 2},
            authenticated=True,
            typed=True,
        )

    payload = SetAccountPermissions(
        mode="custom", permissions=["servers:read", "servers:lifecycle"]
    )
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_call:
        mock_call.return_value = info_payload
        updated = await client.users.async_set_user_permissions(2, payload)
        assert isinstance(updated, AccountPermissionsInfo)
        mock_call.assert_called_once_with(
            "set_account_permissions",
            parameters={"user_id": 2},
            body={
                "mode": "custom",
                "permissions": ["servers:read", "servers:lifecycle"],
            },
            authenticated=True,
            typed=True,
        )

    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_call:
        mock_call.return_value = preview_payload
        preview = await client.users.async_preview_user_permissions(2, payload)
        assert isinstance(preview, AccessPreview)
        assert "servers:lifecycle" in preview.effective_permissions
        mock_call.assert_called_once_with(
            "preview_account_permissions",
            parameters={"user_id": 2},
            body={
                "mode": "custom",
                "permissions": ["servers:read", "servers:lifecycle"],
            },
            authenticated=True,
            typed=True,
        )
