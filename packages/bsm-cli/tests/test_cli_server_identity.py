"""Unit tests for ``bsm-cli server identity`` credential commands."""

import json
import os
import stat
from unittest.mock import AsyncMock

from click.testing import CliRunner

from bsm_cli.__main__ import cli


def _make_client():
    client = AsyncMock()
    client.close = AsyncMock()
    return client


def test_server_identity_cli_commands(monkeypatch, tmp_path):
    """Exercise list, status, generate, save, import, export, and delete CLI commands."""
    client = _make_client()

    async def fake_call(operation_id, **kwargs):
        if operation_id == "list_server_identity_credentials":
            return {
                "status": "success",
                "servers": [
                    {
                        "server_name": "survival",
                        "readiness": "configured",
                        "configured": True,
                        "server_running": False,
                        "curve": "secp384r1",
                        "fingerprint": "sha256:abc123",
                        "updated_at": "2026-12-30T02:00:00Z",
                    }
                ],
            }
        if operation_id == "get_server_identity_credential":
            return {
                "status": "success",
                "identity": {
                    "server_name": kwargs["path_params"]["server_name"],
                    "readiness": "configured",
                    "configured": True,
                    "server_running": False,
                    "curve": "secp384r1",
                    "fingerprint": "sha256:abc123",
                },
            }
        if operation_id == "generate_server_identity_credential":
            return {
                "status": "success",
                "message": "Generated server identity key.",
                "restart_required": False,
                "identity": {
                    "server_name": kwargs["path_params"]["server_name"],
                    "readiness": "configured",
                    "configured": True,
                    "server_running": False,
                    "curve": "secp384r1",
                    "fingerprint": "sha256:def456",
                },
            }
        if operation_id == "save_server_identity_credential":
            return {
                "status": "success",
                "message": "Saved server identity key.",
                "identity": {
                    "server_name": kwargs["path_params"]["server_name"],
                    "readiness": "configured",
                    "configured": True,
                    "server_running": True,
                    "curve": "secp384r1",
                    "fingerprint": "sha256:7890",
                },
            }
        if operation_id == "import_server_identity_credential":
            return {
                "status": "success",
                "message": "Imported server identity key.",
                "restart_required": False,
                "identity": {
                    "server_name": kwargs["path_params"]["server_name"],
                    "readiness": "configured",
                    "configured": True,
                    "server_running": False,
                    "curve": "secp384r1",
                    "fingerprint": "sha256:imp",
                },
            }
        if operation_id == "export_server_identity_credential":
            return (
                "-----BEGIN EC PRIVATE KEY-----\nTEST\n-----END EC PRIVATE KEY-----\n"
            )
        if operation_id == "delete_server_identity_credential":
            return {
                "status": "success",
                "message": "Deleted server identity key.",
                "deleted": True,
                "restart_required": False,
                "identity": {
                    "server_name": kwargs["path_params"]["server_name"],
                    "readiness": "unconfigured",
                    "configured": False,
                    "server_running": False,
                },
            }
        raise AssertionError(f"Unexpected operation: {operation_id}")

    client.async_call_operation = AsyncMock(side_effect=fake_call)
    monkeypatch.setattr("bsm_cli.__main__.BedrockServerManagerApi", lambda **_: client)

    runner = CliRunner()

    # list (--json)
    res = runner.invoke(cli, ["--json", "server", "identity", "list"])
    assert res.exit_code == 0, res.output
    data = json.loads(res.output)
    assert data["servers"][0]["server_name"] == "survival"

    # status
    res = runner.invoke(cli, ["--json", "server", "identity", "status", "survival"])
    assert res.exit_code == 0, res.output
    assert json.loads(res.output)["identity"]["fingerprint"] == "sha256:abc123"

    # generate --overwrite
    res = runner.invoke(
        cli, ["--json", "server", "identity", "generate", "survival", "--overwrite"]
    )
    assert res.exit_code == 0, res.output
    client.async_call_operation.assert_any_call(
        "generate_server_identity_credential",
        path_params={"server_name": "survival"},
        json_data={"overwrite": True},
    )

    # save
    res = runner.invoke(cli, ["--json", "server", "identity", "save", "survival"])
    assert res.exit_code == 0, res.output
    client.async_call_operation.assert_any_call(
        "save_server_identity_credential",
        path_params={"server_name": "survival"},
    )

    # import from file
    pem_in = tmp_path / "in.pem"
    pem_in.write_text(
        "-----BEGIN EC PRIVATE KEY-----\nTEST\n-----END EC PRIVATE KEY-----\n",
        encoding="utf-8",
    )
    res = runner.invoke(
        cli, ["--json", "server", "identity", "import", "survival", "-f", str(pem_in)]
    )
    assert res.exit_code == 0, res.output
    client.async_call_operation.assert_any_call(
        "import_server_identity_credential",
        path_params={"server_name": "survival"},
        json_data={"pem": pem_in.read_text(encoding="utf-8")},
    )

    # export to file with 0600 permissions
    pem_out = tmp_path / "out.pem"
    res = runner.invoke(
        cli, ["--json", "server", "identity", "export", "survival", "-o", str(pem_out)]
    )
    assert res.exit_code == 0, res.output
    assert "BEGIN EC PRIVATE KEY" in pem_out.read_text(encoding="utf-8")
    if os.name != "nt":
        assert stat.S_IMODE(pem_out.stat().st_mode) == 0o600

    # export to stdout
    res = runner.invoke(cli, ["server", "identity", "export", "survival"])
    assert res.exit_code == 0, res.output
    assert "BEGIN EC PRIVATE KEY" in res.output

    # delete --yes
    res = runner.invoke(
        cli, ["--json", "server", "identity", "delete", "survival", "--yes"]
    )
    assert res.exit_code == 0, res.output
    assert json.loads(res.output)["deleted"] is True
