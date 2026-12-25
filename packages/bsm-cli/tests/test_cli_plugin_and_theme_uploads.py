"""Unit tests for plugin and theme upload/delete CLI commands and API client methods."""

import json
from unittest.mock import AsyncMock, MagicMock, patch

from click.testing import CliRunner

from bsm_api_client.models import (
    BaseApiResponse,
    DeletePluginResponse,
    PluginUploadResponse,
    ThemeListResponse,
    ThemeUploadResponse,
)
from bsm_cli.__main__ import cli


def _make_mock_client():
    client = MagicMock()
    client.close = AsyncMock()
    client.plugins = MagicMock()
    client.application = MagicMock()
    return client


def test_cli_plugin_upload_and_delete(tmp_path):
    plugin_file = tmp_path / "my_plugin.py"
    plugin_file.write_text("# plugin\n", encoding="utf-8")

    client = _make_mock_client()
    client.plugins.async_upload_plugin = AsyncMock(
        return_value=PluginUploadResponse(
            status="success",
            plugin_name="my_plugin",
            plugin_type="standalone",
            source="override",
            overrides_builtin=True,
            version="1.0.0",
            author="Tester",
            description="Test",
            permissions=[],
            enabled=False,
            message="Uploaded plugin 'my_plugin' v1.0.0 (overrides built-in plugin).",
        )
    )
    client.plugins.async_delete_plugin = AsyncMock(
        return_value=DeletePluginResponse(
            status="success",
            plugin_name="my_plugin",
            reverted_to_builtin=True,
            message="Removed custom override for 'my_plugin' and reverted to the built-in plugin.",
        )
    )

    runner = CliRunner()
    with patch("bsm_cli.__main__.BedrockServerManagerApi", return_value=client):
        upload_res = runner.invoke(
            cli, ["plugin", "upload", str(plugin_file), "--overwrite"]
        )
        assert upload_res.exit_code == 0, upload_res.output
        assert "overrides built-in" in upload_res.output
        client.plugins.async_upload_plugin.assert_awaited_once_with(
            str(plugin_file), overwrite=True
        )

        del_res = runner.invoke(cli, ["plugin", "delete", "my_plugin", "--yes"])
        assert del_res.exit_code == 0, del_res.output
        assert "reverted to the built-in plugin" in del_res.output
        client.plugins.async_delete_plugin.assert_awaited_once_with("my_plugin")


def test_cli_theme_list_upload_and_delete(tmp_path):
    css_file = tmp_path / "ocean.css"
    css_file.write_text(":root { --bsm-bg: #000; }\n", encoding="utf-8")

    client = _make_mock_client()
    client.application.async_get_themes = AsyncMock(
        return_value=ThemeListResponse(status="success", themes=["default", "ocean"])
    )
    client.application.async_upload_theme = AsyncMock(
        return_value=ThemeUploadResponse(
            status="success",
            theme_name="ocean",
            filename="ocean.css",
            size_bytes=25,
            url="/themes/ocean.css",
            message="Uploaded custom theme 'ocean'.",
        )
    )
    client.application.async_delete_theme = AsyncMock(
        return_value=BaseApiResponse(
            status="success", message="Deleted custom theme 'ocean'."
        )
    )

    runner = CliRunner()
    with patch("bsm_cli.__main__.BedrockServerManagerApi", return_value=client):
        list_res = runner.invoke(cli, ["theme", "list"])
        assert list_res.exit_code == 0, list_res.output
        assert "default" in list_res.output and "ocean" in list_res.output

        upload_res = runner.invoke(
            cli, ["--json", "theme", "upload", str(css_file), "--overwrite"]
        )
        assert upload_res.exit_code == 0, upload_res.output
        parsed = json.loads(upload_res.output)
        assert parsed["theme_name"] == "ocean"
        client.application.async_upload_theme.assert_awaited_once_with(
            str(css_file), overwrite=True
        )

        del_res = runner.invoke(cli, ["theme", "delete", "ocean", "--yes"])
        assert del_res.exit_code == 0, del_res.output
        assert "Deleted custom theme 'ocean'." in del_res.output
        client.application.async_delete_theme.assert_awaited_once_with("ocean")
