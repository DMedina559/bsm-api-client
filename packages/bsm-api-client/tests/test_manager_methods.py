# tests/test_manager_methods.py
from unittest.mock import AsyncMock, patch

import pytest
import pytest_asyncio

from bsm_api_client.api_client import BedrockServerManagerApi
from bsm_api_client.models import (
    AddPlayersPayload,
    InstallServerPayload,
    PermissionsRemovePayload,
    PlayerPayload,
    PruneDownloadsPayload,
    RemovePlayersPayload,
    SettingItemPayload,
    SettingItemResponse,
    UpdatePlayerPayload,
)


@pytest_asyncio.fixture
async def client():
    """Async fixture for a BedrockServerManagerApi instance."""
    client = BedrockServerManagerApi("http://localhost", "admin", "password")
    yield client
    await client.close()


@pytest.mark.asyncio
async def test_get_info(client):
    """Test async_get_info method."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        mock_request.return_value = {
            "status": "success",
            "os_type": "Linux",
            "app_version": "1.0.0",
            "splash_text": "Hello",
            "timezone": "America/Los_Angeles",
        }
        result = await client.application.async_get_info()
        mock_request.assert_called_once_with(
            "get_system_info", authenticated=False, typed=True
        )
        assert result.app_version == "1.0.0"
        assert result.timezone == "America/Los_Angeles"


@pytest.mark.asyncio
async def test_scan_players(client):
    """Test async_scan_players method."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        mock_request.return_value = {
            "status": "success",
            "message": "Scan complete.",
            "details": {
                "total_entries_in_logs": 0,
                "unique_players_submitted_for_saving": 0,
                "actually_saved_or_updated_in_db": 0,
            },
        }
        result = await client.players.async_scan_players()
        mock_request.assert_called_once_with(
            "scan_players", authenticated=True, typed=True
        )
        assert result.status == "success"


@pytest.mark.asyncio
async def test_get_players(client):
    """Test async_get_players method."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        mock_request.return_value = {
            "status": "success",
            "players": [{"id": 1, "name": "player1", "xuid": "123"}],
        }
        result = await client.players.async_get_players()
        mock_request.assert_called_once_with(
            "list_players", authenticated=True, typed=True
        )
        assert len(result.players) == 1
        assert (
            getattr(result.players[0], "name", result.players[0].get("name", None))
            == "player1"
        )


@pytest.mark.asyncio
async def test_add_players(client):
    """Test async_add_players method."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        payload = AddPlayersPayload(
            players=[
                PlayerPayload(name="player1", xuid="123"),
                PlayerPayload(name="player2", xuid="456"),
            ]
        )
        mock_request.return_value = {
            "status": "success",
            "message": "Players added.",
            "applied": ["123", "456"],
            "skipped": [],
        }
        result = await client.players.async_add_players(payload)
        mock_request.assert_called_once_with(
            "add_players", body=payload.model_dump(), authenticated=True, typed=True
        )
        assert result.status == "success"
        assert result.applied == ["123", "456"]


@pytest.mark.asyncio
async def test_update_and_remove_players(client):
    """Test async_update_player and async_remove_players methods."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        update_payload = UpdatePlayerPayload(name="SteveNew", xuid="2535412345678901")
        mock_request.return_value = {
            "status": "success",
            "message": "Player updated.",
            "player": {"id": 1, "name": "SteveNew", "xuid": "2535412345678901"},
        }
        updated = await client.players.async_update_player(1, update_payload)
        assert updated.player.name == "SteveNew"
        mock_request.assert_called_once_with(
            "update_player",
            parameters={"player_id": 1},
            body=update_payload.model_dump(mode="json", exclude_none=True),
            authenticated=True,
            typed=True,
        )

        mock_request.reset_mock()
        remove_payload = RemovePlayersPayload(player_ids=[1])
        mock_request.return_value = {
            "status": "success",
            "message": "Removed 1 player(s).",
            "applied": ["1"],
            "skipped": [],
        }
        removed = await client.players.async_remove_players(remove_payload)
        assert removed.applied == ["1"]
        mock_request.assert_called_once_with(
            "remove_players",
            body=remove_payload.model_dump(),
            authenticated=True,
            typed=True,
        )


@pytest.mark.asyncio
async def test_remove_server_permissions(client):
    """Test async_remove_server_permissions method."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        payload = PermissionsRemovePayload(players=["2535412345678901"])
        mock_request.return_value = {
            "status": "success",
            "message": "Removed 1 permission(s).",
            "server_name": "test_server",
            "applied": ["2535412345678901"],
            "skipped": [],
        }
        result = await client.servers.async_remove_server_permissions(
            "test_server", payload
        )
        assert result.applied == ["2535412345678901"]
        mock_request.assert_called_once_with(
            "remove_permissions",
            parameters={"server_name": "test_server"},
            body=payload.model_dump(),
            authenticated=True,
            typed=True,
        )


@pytest.mark.asyncio
async def test_get_all_settings(client):
    """Test async_get_all_settings method."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        mock_request.return_value = {
            "status": "success",
            "settings": {"web": {"port": 8080}},
        }
        result = await client.application.async_get_all_settings()
        mock_request.assert_called_once_with(
            "get_settings", authenticated=True, typed=True
        )
        assert result.settings["web"]["port"] == 8080


@pytest.mark.asyncio
async def test_set_setting(client):
    """Test async_set_setting method."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        assert SettingItemResponse is SettingItemPayload
        payload = SettingItemPayload(key="web.port", value=8081)
        mock_request.return_value = {"status": "success", "message": "Setting updated."}
        result = await client.application.async_set_setting(payload)
        mock_request.assert_called_once_with(
            "set_setting", body=payload.model_dump(), authenticated=True, typed=True
        )
        assert result.status == "success"


@pytest.mark.asyncio
async def test_reload_settings(client):
    """Test async_reload_settings method."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        mock_request.return_value = {
            "status": "success",
            "message": "Settings reloaded.",
        }
        result = await client.application.async_reload_settings()
        mock_request.assert_called_once_with(
            "reload_settings", authenticated=True, typed=True
        )
        assert result.status == "success"


@pytest.mark.asyncio
async def test_prune_downloads(client):
    """Test async_prune_downloads method."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        payload = PruneDownloadsPayload(directory="stable", keep=2)
        mock_request.return_value = {
            "status": "success",
            "message": "Downloads pruned.",
        }
        result = await client.application.async_prune_downloads(payload)
        mock_request.assert_called_once_with(
            "prune_downloads", body=payload.model_dump(), authenticated=True, typed=True
        )
        assert result.status == "success"


@pytest.mark.asyncio
async def test_install_new_server(client):
    """Test async_install_new_server method."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        payload = InstallServerPayload(
            server_name="test-server", server_version="LATEST", overwrite=True
        )
        mock_request.return_value = {
            "status": "accepted",
            "server_name": "test-server",
            "message": "Installation started.",
            "task_id": "test-task-id",
        }
        result = await client.servers.async_install_new_server(payload)
        mock_request.assert_called_once_with(
            "install_server", body=payload.model_dump(), authenticated=True, typed=True
        )
        assert result.status == "accepted"
        assert result.task_id == "test-task-id"


@pytest.mark.asyncio
async def test_get_install_status(client):
    """Test async_get_task_status method."""
    with patch.object(
        client, "async_call_generated", new_callable=AsyncMock
    ) as mock_request:
        task_id = "test-task-id"
        mock_request.return_value = {
            "id": task_id,
            "status": "completed",
            "message": "Installation complete.",
        }
        result = await client.tasks.async_get_task_status(task_id)
        mock_request.assert_called_once_with(
            "get_task_status",
            parameters={"task_id": task_id},
            authenticated=True,
            typed=True,
        )
        assert result.status == "completed"
