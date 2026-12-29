"""Tests for bsm-cli player commands (list, show, update with user linking)."""

import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

from click.testing import CliRunner

from bsm_api_client.models import (
    GetAllKnownPlayersResponse,
    GetPlayerHistoryResponse,
    GetPlayerResponse,
    LinkPlayerUserResponse,
    UpdatePlayerResponse,
)
from bsm_cli.__main__ import cli


def _make_player_dict(**overrides):
    base = {
        "id": 7,
        "name": "Steve",
        "xuid": "1234567890",
        "alias": "Builder",
        "notes": "VIP player",
        "user_id": 2,
        "linked_username": "admin",
        "is_online": True,
        "online_servers": ["survival"],
        "last_server": "survival",
        "first_seen_at": "2026-12-01T00:00:00Z",
        "last_seen_at": "2026-12-28T12:00:00Z",
        "custom": {"rank": "vip"},
    }
    base.update(overrides)
    return base


def _patch_client(monkeypatch, players_mock):
    client = SimpleNamespace(players=players_mock, close=AsyncMock())
    monkeypatch.setattr("bsm_cli.__main__.BedrockServerManagerApi", lambda **kw: client)
    monkeypatch.setattr(
        "bsm_cli.__main__.Config",
        lambda: SimpleNamespace(
            base_url="http://localhost",
            jwt_token="tok",
            username=None,
            password=None,
            verify_ssl=True,
            trusted_device=lambda: None,
        ),
    )
    return client


def test_player_list_and_show(monkeypatch):
    p_dict = _make_player_dict()
    players_mock = SimpleNamespace(
        async_get_players=AsyncMock(
            return_value=GetAllKnownPlayersResponse.model_validate(
                {"status": "success", "players": [p_dict]}
            )
        ),
        async_get_player=AsyncMock(
            return_value=GetPlayerResponse.model_validate(
                {"status": "success", "player": p_dict}
            )
        ),
        async_get_player_history=AsyncMock(
            return_value=GetPlayerHistoryResponse.model_validate(
                {
                    "status": "success",
                    "player_id": 7,
                    "total_sessions": 4,
                    "total_playtime_seconds": 7200,
                    "sessions": [],
                    "per_server": [],
                    "name_history": [],
                }
            )
        ),
    )
    _patch_client(monkeypatch, players_mock)
    runner = CliRunner()

    res_list = runner.invoke(cli, ["player", "list"])
    assert res_list.exit_code == 0, res_list.output
    assert "Steve" in res_list.output
    assert "Builder" in res_list.output
    assert "Online (survival)" in res_list.output
    assert "admin" in res_list.output

    res_show = runner.invoke(cli, ["player", "show", "7", "--history"])
    assert res_show.exit_code == 0, res_show.output
    assert "VIP player" in res_show.output
    assert "4 session(s)" in res_show.output
    assert '"rank": "vip"' in res_show.output

    res_json = runner.invoke(cli, ["--json", "player", "show", "7", "--history"])
    assert res_json.exit_code == 0, res_json.output
    parsed = json.loads(res_json.output)
    assert parsed["player"]["id"] == 7
    assert parsed["history"]["total_sessions"] == 4


def test_player_update_user_link_and_optional_name(monkeypatch):
    p_dict = _make_player_dict()
    players_mock = SimpleNamespace(
        async_get_player=AsyncMock(
            return_value=GetPlayerResponse.model_validate(
                {"status": "success", "player": p_dict}
            )
        ),
        async_update_player=AsyncMock(
            return_value=UpdatePlayerResponse.model_validate(
                {"status": "success", "message": "Updated", "player": p_dict}
            )
        ),
        async_link_player_user=AsyncMock(
            return_value=LinkPlayerUserResponse.model_validate(
                {"status": "success", "message": "Unlinked", "player": p_dict}
            )
        ),
    )
    _patch_client(monkeypatch, players_mock)
    runner = CliRunner()

    res = runner.invoke(
        cli, ["player", "update", "7", "--alias", "Master", "--unlink-user"]
    )
    assert res.exit_code == 0, res.output
    players_mock.async_update_player.assert_awaited_once()
    players_mock.async_link_player_user.assert_awaited_once()
    link_payload = players_mock.async_link_player_user.call_args.args[1]
    assert link_payload.user_id is None

    bad = runner.invoke(
        cli, ["player", "update", "7", "--user-id", "2", "--unlink-user"]
    )
    assert bad.exit_code != 0
