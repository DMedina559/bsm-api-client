"""Unit tests for ``bsm-cli properties packet-limit`` commands."""

import json
from unittest.mock import AsyncMock

from click.testing import CliRunner

from bsm_cli.__main__ import cli


def test_packet_limit_cli_commands(monkeypatch, tmp_path):
    """Exercise get, set, and reload subcommands under ``properties packet-limit``."""
    client = AsyncMock()
    client.close = AsyncMock()

    sample_cfg = {
        "limitGroups": [
            {
                "minecraftPacketIds": [193, 4],
                "algorithm": {
                    "name": "BucketPacketLimitAlgorithm",
                    "params": {"drainRatePerSec": 0.0013, "maxBucketSize": 1},
                },
            }
        ]
    }

    async def fake_call(operation_id, **kwargs):
        if operation_id == "get_packet_limit_config":
            return {
                "status": "success",
                "server_name": kwargs["path_params"]["server_name"],
                "exists": True,
                "config": sample_cfg,
                "raw_content": json.dumps(sample_cfg),
            }
        if operation_id == "set_packet_limit_config":
            return {
                "status": "success",
                "server_name": kwargs["path_params"]["server_name"],
                "message": "Packet rate limit configuration updated successfully.",
                "config": kwargs["json_data"]["config"],
            }
        if operation_id == "reload_packet_limit_config":
            return {
                "status": "success",
                "server_name": kwargs["path_params"]["server_name"],
                "reloaded": True,
                "message": "Reloaded packet rate limit configuration on running server.",
            }
        raise AssertionError(f"Unexpected operation: {operation_id}")

    client.async_call_operation = AsyncMock(side_effect=fake_call)
    monkeypatch.setattr("bsm_cli.__main__.BedrockServerManagerApi", lambda **_: client)

    runner = CliRunner()

    # get
    res = runner.invoke(
        cli, ["--json", "properties", "packet-limit", "get", "survival"]
    )
    assert res.exit_code == 0, res.output
    assert json.loads(res.output)["exists"] is True

    # set from JSON file
    cfg_file = tmp_path / "packetlimitconfig.json"
    cfg_file.write_text(json.dumps(sample_cfg), encoding="utf-8")
    res = runner.invoke(
        cli,
        [
            "--json",
            "properties",
            "packet-limit",
            "set",
            "survival",
            "-f",
            str(cfg_file),
        ],
    )
    assert res.exit_code == 0, res.output
    client.async_call_operation.assert_any_call(
        "set_packet_limit_config",
        path_params={"server_name": "survival"},
        json_data={"config": sample_cfg},
    )

    # reload
    res = runner.invoke(
        cli, ["--json", "properties", "packet-limit", "reload", "survival"]
    )
    assert res.exit_code == 0, res.output
    assert json.loads(res.output)["reloaded"] is True
