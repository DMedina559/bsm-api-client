"""Unit tests for custom install ZIP commands and backup stop/start flag in bsm-cli."""

from unittest.mock import AsyncMock, MagicMock, patch

from click.testing import CliRunner

from bsm_api_client.models import (
    BaseApiResponse,
    CustomZipInfo,
    CustomZipsResponse,
    CustomZipUploadResponse,
)
from bsm_cli.__main__ import cli


def _make_client():
    client = MagicMock()
    client.close = AsyncMock()
    client.application = MagicMock()
    client.backups = MagicMock()
    client.tasks = MagicMock()
    return client


def test_backup_create_passes_stop_start_server_flag():
    runner = CliRunner()
    client = _make_client()
    client.backups.async_create = AsyncMock(return_value={"task_id": "t-1"})

    with (
        patch("bsm_cli.__main__.Config") as mock_config,
        patch("bsm_cli.__main__.BedrockServerManagerApi", return_value=client),
        patch("bsm_cli.backup.monitor_task", new=AsyncMock()) as mock_monitor,
    ):
        mock_config.return_value.base_url = "http://localhost:11325"
        mock_config.return_value.jwt_token = "tok"
        mock_config.return_value.username = None
        mock_config.return_value.password = None
        mock_config.return_value.verify_ssl = True
        mock_config.return_value.trusted_device.return_value = None

        result = runner.invoke(
            cli, ["backup", "create", "-s", "alpha", "--stop-start-server"]
        )

    assert result.exit_code == 0, result.output
    client.backups.async_create.assert_awaited_once_with(
        "alpha", None, stop_start_server=True
    )
    mock_monitor.assert_awaited_once()


def test_server_custom_zips_list_upload_delete(tmp_path):
    runner = CliRunner()
    zip_file = tmp_path / "custom.zip"
    zip_file.write_bytes(b"PK\x05\x06" + b"\x00" * 18)

    client = _make_client()
    client.application.async_get_custom_zips = AsyncMock(
        return_value=CustomZipsResponse(
            status="success",
            custom_zips=["custom.zip"],
            items=[
                CustomZipInfo(
                    filename="custom.zip",
                    size_bytes=22,
                    detected_version="1.21.99.01",
                    modified_at="2026-12-22T00:00:00Z",
                )
            ],
        )
    )
    client.application.async_upload_custom_zip = AsyncMock(
        return_value=CustomZipUploadResponse(
            status="success",
            filename="custom.zip",
            size_bytes=22,
            detected_version="1.21.99.01",
            message="Uploaded.",
        )
    )
    client.application.async_delete_custom_zip = AsyncMock(
        return_value=BaseApiResponse(status="success", message="Deleted.")
    )

    with (
        patch("bsm_cli.__main__.Config") as mock_config,
        patch("bsm_cli.__main__.BedrockServerManagerApi", return_value=client),
    ):
        mock_config.return_value.base_url = "http://localhost:11325"
        mock_config.return_value.jwt_token = "tok"
        mock_config.return_value.username = None
        mock_config.return_value.password = None
        mock_config.return_value.verify_ssl = True
        mock_config.return_value.trusted_device.return_value = None

        list_res = runner.invoke(cli, ["--json", "server", "custom-zips", "list"])
        upload_res = runner.invoke(
            cli,
            [
                "--json",
                "server",
                "custom-zips",
                "upload",
                str(zip_file),
                "--overwrite",
            ],
        )
        delete_res = runner.invoke(
            cli, ["--json", "server", "custom-zips", "delete", "custom.zip", "--yes"]
        )

    assert list_res.exit_code == 0, list_res.output
    assert upload_res.exit_code == 0, upload_res.output
    assert delete_res.exit_code == 0, delete_res.output
    client.application.async_get_custom_zips.assert_awaited_once()
    client.application.async_upload_custom_zip.assert_awaited_once_with(
        str(zip_file), overwrite=True
    )
    client.application.async_delete_custom_zip.assert_awaited_once_with("custom.zip")
