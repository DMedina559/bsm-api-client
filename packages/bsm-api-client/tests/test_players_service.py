"""Tests for PlayersService ID-keyed player, linking, history, and custom data methods."""

from unittest.mock import AsyncMock

import pytest

from bsm_api_client import BedrockServerManagerApi
from bsm_api_client.models import (
    LinkPlayerUserPayload,
    PlayerCustomValuePayload,
)


@pytest.mark.asyncio
async def test_players_service_extended_methods():
    client = BedrockServerManagerApi(base_url="http://localhost", jwt_token="token")
    try:
        player_payload = {
            "id": 7,
            "name": "Steve",
            "xuid": "1234567890",
            "alias": "Builder",
            "notes": "VIP",
            "user_id": 2,
            "linked_username": "admin",
            "is_online": True,
            "online_servers": ["survival"],
            "last_server": "survival",
            "custom": {"rank": "vip"},
        }
        client.players.async_call_generated = AsyncMock(
            side_effect=[
                {"status": "success", "player": player_payload},
                {"status": "success", "message": "Linked", "player": player_payload},
                {
                    "status": "success",
                    "player_id": 7,
                    "total_sessions": 3,
                    "total_playtime_seconds": 3600,
                    "sessions": [],
                    "per_server": [],
                    "name_history": [],
                },
                {
                    "status": "success",
                    "player_id": 7,
                    "key": "rank",
                    "value": "vip",
                    "found": True,
                },
                {
                    "status": "success",
                    "message": "Saved",
                    "player_id": 7,
                    "key": "rank",
                    "custom": {"rank": "vip"},
                },
                {
                    "status": "success",
                    "message": "Deleted",
                    "player_id": 7,
                    "key": "rank",
                    "deleted": True,
                },
            ]
        )

        got = await client.players.async_get_player(7)
        assert got.player.id == 7
        assert got.player.alias == "Builder"
        assert got.player.linked_username == "admin"

        linked = await client.players.async_link_player_user(
            7, LinkPlayerUserPayload(user_id=None)
        )
        assert linked.player.id == 7
        assert client.players.async_call_generated.call_args_list[1].kwargs["body"] == {
            "user_id": None
        }

        history = await client.players.async_get_player_history(7, limit=10)
        assert history.total_sessions == 3
        assert client.players.async_call_generated.call_args_list[2].kwargs[
            "parameters"
        ] == {"player_id": 7, "limit": 10}

        val = await client.players.async_get_player_custom_value(7, "rank")
        assert val.value == "vip"

        saved = await client.players.async_set_player_custom_value(
            7, PlayerCustomValuePayload(key="rank", value="vip")
        )
        assert saved.key == "rank"

        deleted = await client.players.async_delete_player_custom_value(7, "rank")
        assert deleted.key == "rank"
    finally:
        await client.close()


@pytest.mark.asyncio
async def test_players_service_validation():
    client = BedrockServerManagerApi(base_url="http://localhost", jwt_token="token")
    try:
        with pytest.raises(ValueError, match="positive integer"):
            await client.players.async_get_player(0)
        with pytest.raises(ValueError, match="positive integer"):
            await client.players.async_link_player_user(
                0, LinkPlayerUserPayload(user_id=1)
            )
        with pytest.raises(ValueError, match="positive integer"):
            await client.players.async_get_player_history(0)
        with pytest.raises(ValueError, match="cannot be empty"):
            await client.players.async_get_player_custom_value(1, "  ")
        with pytest.raises(ValueError, match="cannot be empty"):
            await client.players.async_delete_player_custom_value(1, "")
    finally:
        await client.close()
