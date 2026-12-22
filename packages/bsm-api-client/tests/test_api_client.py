# tests/test_api_client.py
from unittest.mock import AsyncMock, patch

import pytest
import pytest_asyncio

from bsm_api_client.api_client import BedrockServerManagerApi
from bsm_api_client.models import (
    AllowlistAddPayload,
    AllowlistPlayerPayload,
    AllowlistRemovePayload,
    BanAddRequest,
    BanPlayerPayload,
    BanRemoveRequest,
    PermissionsSetPayload,
    PlayerPermissionPayload,
    PropertiesPayload,
)


@pytest_asyncio.fixture
async def client():
    """Async fixture for a BedrockServerManagerApi instance."""
    client = BedrockServerManagerApi("http://localhost", "admin", "password")
    yield client
    await client.close()


@pytest.mark.asyncio
async def test_get_custom_zips(client):
    """Test get_custom_zips method."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        mock_request.return_value = {
            "status": "success",
            "custom_zips": ["zip1.zip", "zip2.zip"],
        }
        result = await client.application.async_get_custom_zips()
        mock_request.assert_called_once_with(
            "list_downloads", authenticated=True, typed=True
        )
        assert result.custom_zips == ["zip1.zip", "zip2.zip"]


@pytest.mark.asyncio
async def test_get_themes(client):
    """Test get_themes method."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        mock_request.return_value = {
            "status": "success",
            "themes": ["dark"],
        }
        result = await client.application.async_get_themes()
        mock_request.assert_called_once_with(
            "list_themes", authenticated=True, typed=True
        )
        assert result.status == "success"
        assert result.themes == ["dark"]


@pytest.mark.asyncio
async def test_prune_server_backups(client):
    """Test async_prune_server_backups method."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        mock_request.return_value = {
            "status": "accepted",
            "task_id": "test-task",
            "message": "Pruning initiated.",
        }
        result = await client.content.async_prune_server_backups("test-server")
        mock_request.assert_called_once_with(
            "prune_backups",
            parameters={"server_name": "test-server"},
            body=None,
            authenticated=True,
            typed=True,
        )
        assert result.status == "accepted"


@pytest.mark.asyncio
async def test_set_server_permissions(client):
    """Test async_set_server_permissions method."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        players = [
            PlayerPermissionPayload(name="Player1", xuid="123", permission="member"),
            PlayerPermissionPayload(name="Player2", xuid="456", permission="operator"),
        ]
        payload = PermissionsSetPayload(players=players)
        mock_request.return_value = {
            "server_name": "test-server",
            "status": "success",
            "message": "Permissions updated.",
            "applied": ["123", "456"],
            "skipped": [],
            "failed": {},
        }
        result = await client.servers.async_set_server_permissions(
            "test-server", payload
        )
        mock_request.assert_called_once_with(
            "set_permissions",
            parameters={"server_name": "test-server"},
            body=payload.model_dump(),
            authenticated=True,
            typed=True,
        )
        assert result.status == "success"
        assert result.applied == ["123", "456"]


@pytest.mark.asyncio
async def test_batch_allowlist_and_bans(client):
    """Test batch allowlist and ban client methods."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        allowlist_add = AllowlistAddPayload(
            players=[
                AllowlistPlayerPayload(name="Steve", ignoresPlayerLimit=True),
                AllowlistPlayerPayload(name="Alex"),
            ]
        )
        mock_request.return_value = {
            "server_name": "test-server",
            "status": "partial",
            "message": "Updated allowlist.",
            "applied": ["Steve"],
            "skipped": ["Alex"],
            "failed": {},
        }
        add_res = await client.servers.async_add_server_allowlist(
            "test-server", allowlist_add
        )
        assert add_res.status == "partial"
        assert add_res.applied == ["Steve"]
        assert add_res.skipped == ["Alex"]

        allowlist_rm = AllowlistRemovePayload(players=["Steve", "Alex"])
        mock_request.return_value = {
            "server_name": "test-server",
            "status": "success",
            "message": "Removed players.",
            "applied": ["Steve", "Alex"],
            "skipped": [],
            "failed": {},
        }
        rm_res = await client.servers.async_remove_server_allowlist_players(
            "test-server", allowlist_rm
        )
        assert rm_res.applied == ["Steve", "Alex"]

        ban_add = BanAddRequest(
            players=[
                BanPlayerPayload(name="Griefer1", xuid="111", reason="griefing"),
                BanPlayerPayload(name="Griefer2", xuid="222", reason="griefing"),
            ]
        )
        mock_request.return_value = {
            "server_name": "test-server",
            "status": "success",
            "message": "Banned players.",
            "applied": ["111", "222"],
            "skipped": [],
            "failed": {},
        }
        ban_res = await client.servers.async_add_server_ban("test-server", ban_add)
        assert ban_res.applied == ["111", "222"]

        ban_rm = BanRemoveRequest(players=["111", "222"])
        mock_request.return_value = {
            "server_name": "test-server",
            "status": "success",
            "message": "Unbanned players.",
            "applied": ["111", "222"],
            "skipped": [],
            "failed": {},
        }
        unban_res = await client.servers.async_remove_server_ban("test-server", ban_rm)
        assert unban_res.applied == ["111", "222"]


@pytest.mark.asyncio
async def test_update_server_properties(client):
    """Test async_update_server_properties method."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        properties = {"level-name": "new-world", "gamemode": "survival"}
        payload = PropertiesPayload(properties=properties)
        mock_request.return_value = {
            "status": "success",
            "server_name": "test_server",
            "message": "Properties updated.",
        }
        result = await client.servers.async_update_server_properties(
            "test-server", payload
        )
        mock_request.assert_called_once_with(
            "set_properties",
            parameters={"server_name": "test-server"},
            body=payload.model_dump(),
            authenticated=True,
            typed=True,
        )
        assert result.status == "success"


@pytest.mark.asyncio
async def test_reload_plugins(client):
    """Test async_reload_plugins method."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        mock_request.return_value = {
            "status": "success",
            "message": "Plugins reloaded.",
        }
        result = await client.plugins.async_reload_plugins()
        mock_request.assert_called_once_with(
            "reload_plugins", authenticated=True, typed=True
        )
        assert result.status == "success"


@pytest.mark.asyncio
async def test_facade_response_validation_uses_safe_api_errors(client):
    from bsm_api_client.exceptions import APIError

    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as operation:
        operation.return_value = {"servers": "private-response-value"}
        with pytest.raises(APIError) as error:
            await client.servers.async_get_servers()
    assert "GetAllServersDataResponse" in str(error.value)
    assert error.value.response_data["validation_errors"]
    assert "private-response-value" not in str(error.value.response_data)


@pytest.mark.asyncio
async def test_setting_and_plugin_diagnostics_exclude_payload_secrets(client, caplog):
    import logging

    from bsm_api_client.models import ServerSettingItemPayload, TriggerEventPayload

    caplog.set_level(logging.DEBUG, logger="bsm_api_client")
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as operation:
        operation.side_effect = [
            {"status": "success", "message": "Saved", "server_name": "test"},
            {
                "status": "success",
                "message": "Dispatched",
                "details": {"event_id": "event", "listeners_called": 0, "failures": []},
            },
        ]
        await client.servers.async_set_server_setting(
            "test",
            ServerSettingItemPayload(
                key="custom.secret", value="private-setting-value"
            ),
        )
        await client.plugins.async_trigger_plugin_event(
            TriggerEventPayload(
                event_name="demo:update", payload={"token": "private-plugin-token"}
            )
        )
    assert "private-setting-value" not in caplog.text
    assert "private-plugin-token" not in caplog.text
